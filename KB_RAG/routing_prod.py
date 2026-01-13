import os
import sys
import time
import re
from openinference.semconv.resource import ResourceAttributes
from opentelemetry import trace
from opentelemetry.trace import Status, StatusCode
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from phoenix.config import get_env_host, get_env_port
from openinference.semconv.trace import OpenInferenceSpanKindValues, SpanAttributes
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from typing import List, Dict, Any, Optional
import pandas as pd
from src.retriever_exp import retriever_exp
from src.retriever import retriever
from src.ranking import rerank_chunks
from src.augmented import generate_augmented_prompt
from src.stagger import staggered_summarization1, staggered_summarization2
import json
from src.llm_response import get_response

from utils.util import *

def get_chunks_df(response):
    try:
        if not response:
            print("No response to process.")
            return pd.DataFrame()
        retrieved_chunks = response.get("retrieved_chunks", [])
        if not retrieved_chunks:
            print("No chunks retrieved.")
            return pd.DataFrame()
        return pd.json_normalize(retrieved_chunks)
    except Exception as e:
        print(f"Error processing response: {e}")
        return pd.DataFrame()


def remove_duplicate_chunks(retrieved_chunks):
    seen_chunks = set()
    unique_chunks = []

    for chunk_data in retrieved_chunks:
        chunk_text = chunk_data["chunk"]  # You can also use "chunk_id" if available
        if chunk_text not in seen_chunks:
            seen_chunks.add(chunk_text)
            unique_chunks.append(chunk_data)
    return unique_chunks

def routing_prod(payload):
    print("payload are ",payload)
    module_name = payload.get("module_name")
    domain_category = payload.get("domain_category")
    module_version = payload.get("module_version")
    rag_name = module_name+"_"+domain_category+"_"+module_version
    print("rag_name is ", rag_name)
    stagger = payload.get("stagger")
    stagger_model = payload.get("stagger_model")
    llm_model = payload.get("model_parameter").get("model")
    prompt = payload.get("prompt")
    behaviour = payload.get("behaviour")
    instruction = payload.get("instructions")
    print("rag_name ",rag_name)
    resource = Resource(attributes={
        ResourceAttributes.PROJECT_NAME: rag_name
    })
    tracer_provider = TracerProvider(resource=resource)
    trace.set_tracer_provider(tracer_provider)
    tracer = trace.get_tracer(__name__)
    collector_endpoint = f"http://{PHOENIX_HOST}:{PHOENIX_PORT}/v1/traces"
    span_exporter = OTLPSpanExporter(endpoint=collector_endpoint)
    simple_span_processor = SimpleSpanProcessor(span_exporter=span_exporter)
    trace.get_tracer_provider().add_span_processor(simple_span_processor)

    with tracer.start_as_current_span("User Query") as user_query:
        user_query.set_attribute(SpanAttributes.OPENINFERENCE_SPAN_KIND, OpenInferenceSpanKindValues.CHAIN.value)
        user_query.set_attribute(SpanAttributes.INPUT_VALUE, prompt)
        user_query.set_attribute(SpanAttributes.LLM_MODEL_NAME, llm_model)
        with tracer.start_as_current_span("Prompt Augmentation") as prompt_augmentation:
            prompt_augmentation.set_attribute(
                SpanAttributes.OPENINFERENCE_SPAN_KIND, OpenInferenceSpanKindValues.CHAIN.value
            )
            prompt_augmentation.set_attribute("llm.modal", llm_model)
            with tracer.start_as_current_span("Fetch Chunks") as fetch_chunks:
                fetch_chunks.set_attribute(
                    SpanAttributes.OPENINFERENCE_SPAN_KIND, OpenInferenceSpanKindValues.CHAIN.value
                )
                fetched_chunks = []
                # if module_name.lower() == "rca_experiment_inference":
                fetched_chunks = retriever_exp(payload)
                fetch_chunks.set_attribute("total chunks", len(fetched_chunks.get("retrieved_chunks")))
                re_ranking_chunks_df = get_chunks_df(fetched_chunks)
                print("fetched_chunks ",fetched_chunks)

                for i, row in re_ranking_chunks_df.iterrows():
                    fetch_chunks.set_attribute(f"chunk_#_0{i+1}.chunk_text", f"{row['chunk']}")
                    fetch_chunks.set_attribute(f"chunk_#_0{i+1}.reranker_rank", f"{row['reranker_rank']}")
                    fetch_chunks.set_attribute(f"chunk_#_0{i+1}.reranker_score", f"{row['reranker_score']}")
                    fetch_chunks.set_attribute(f"chunk_#_0{i+1}.metadata.chunk_id", f"{row['metadata.chunk_id']}")
                    fetch_chunks.set_attribute(f"chunk_#_0{i+1}.metadata.source_document", f"{row['metadata.source_document']}")
                    fetch_chunks.set_attribute(f"chunk_#_0{i+1}.metadata.retrieval_rank", f"{row['metadata.retrieval_rank']}")
                    fetch_chunks.set_attribute(f"chunk_#_0{i+1}.metadata.retrieval_score", f"{row['metadata.retrieval_score']}")


                # else:
                #     fetched_chunks = retriever_exp(payload)
                #     fetch_chunks.set_attribute("total chunks", len(fetched_chunks.get("retrieved_chunks")))
                #     with tracer.start_as_current_span("Re-Ranking Chunks") as re_ranking_chunks:
                #         re_ranking_chunks.set_attribute(SpanAttributes.OPENINFERENCE_SPAN_KIND, OpenInferenceSpanKindValues.CHAIN.value)
                    
                #         reranked_chunks = rerank_chunks(rerank_api_url, fetched_chunks, RE_RANKED_CHUNK_LIMIT)
                #         # reranked_chunks = rerank_chunks(rerank_api_url, fetched_chunks, 10)
                #         re_ranking_chunks_df = get_chunks_df(reranked_chunks)

                #         for i, row in re_ranking_chunks_df.iterrows():
                #             # print("row['chunk'] ",row['chunk'])
                #             re_ranking_chunks.set_attribute(f"chunk_#_0{i+1}.chunk_text", f"{row['chunk']}")
                #             re_ranking_chunks.set_attribute(f"chunk_#_0{i+1}.reranker_rank", f"{row['reranker_rank']}")
                #             re_ranking_chunks.set_attribute(f"chunk_#_0{i+1}.reranker_score", f"{row['reranker_score']}")
                #             re_ranking_chunks.set_attribute(f"chunk_#_0{i+1}.metadata.chunk_id", f"{row['metadata.chunk_id']}")
                #             re_ranking_chunks.set_attribute(f"chunk_#_0{i+1}.metadata.source_document", f"{row['metadata.source_document']}")
                #             re_ranking_chunks.set_attribute(f"chunk_#_0{i+1}.metadata.retrieval_rank", f"{row['metadata.retrieval_rank']}")
                #             re_ranking_chunks.set_attribute(f"chunk_#_0{i+1}.metadata.retrieval_score", f"{row['metadata.retrieval_score']}")
                #         fetched_chunks = reranked_chunks
            if stagger.lower() == "yes":   
                with tracer.start_as_current_span("Staggered Summarization") as staggered_summary:
                    staggered_summary.set_attribute(SpanAttributes.OPENINFERENCE_SPAN_KIND, OpenInferenceSpanKindValues.CHAIN.value)
                    fetched_chunks["retrieved_chunks"] = remove_duplicate_chunks(fetched_chunks["retrieved_chunks"])

                    print("before staggered_summarization1  ")
                    print("-----------------------------------------------------")
                    
                    summarized_results = staggered_summarization1(fetched_chunks["retrieved_chunks"],prompt,stagger_model,payload)
                    fetched_chunks["retrieved_chunks"] = summarized_results
                    
                    print("1")

                    summarized_results1 = staggered_summarization2(fetched_chunks["retrieved_chunks"],prompt,stagger_model,payload)
                    fetched_chunks["retrieved_chunks"] = summarized_results1
                    
                    print("2")
                    staggered_chunks_df = get_chunks_df(fetched_chunks)
                    for i, row in staggered_chunks_df.iterrows():
                        staggered_summary.set_attribute(f"chunk_#_0{i+1}.text", f"{row['chunk']}")
                    # fetched_chunks = filtered_chunks
            else:
                print("continue")
                # fetched_chunks = filtered_chunks
            # print("fetched_chunks is ",fetched_chunks)

            with tracer.start_as_current_span("total Chunks") as total_chunks:
                total_chunks.set_attribute(
                    SpanAttributes.OPENINFERENCE_SPAN_KIND, OpenInferenceSpanKindValues.CHAIN.value
                )
                total_chunks.set_attribute("total chunks", len(fetched_chunks.get("retrieved_chunks")))

            
            with tracer.start_as_current_span("Generating Augmented Prompt") as generating_augmented_prompt:
                generating_augmented_prompt.set_attribute(SpanAttributes.OPENINFERENCE_SPAN_KIND, OpenInferenceSpanKindValues.CHAIN.value)
                generating_augmented_prompt.set_attribute("total chunks", len(fetched_chunks.get("retrieved_chunks")))
                augmented_prompt, context = generate_augmented_prompt(
                    behaviour = behaviour,
                    user_queries=prompt,
                    context_chunks=fetched_chunks,
                    instruction = instruction,
                    limit= limit,
                    llm_model=llm_model
                )
                generating_augmented_prompt.set_attribute(SpanAttributes.OUTPUT_VALUE, augmented_prompt)
            with tracer.start_as_current_span("LLM Response") as llm_response:
                llm_response.set_attribute(SpanAttributes.OPENINFERENCE_SPAN_KIND, OpenInferenceSpanKindValues.CHAIN.value)
                llm_summary=get_response(augmented_prompt,llm_model,payload)
                print("llm_summary is ",llm_summary)

                llm_response.set_attribute(SpanAttributes.OUTPUT_VALUE, json.dumps(llm_summary))
        user_query.set_attribute(SpanAttributes.OUTPUT_VALUE, json.dumps(llm_summary))
    return llm_summary