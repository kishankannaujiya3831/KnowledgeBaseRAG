import os
import sys
import time
import re
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.cns_llm_api import get_response_from_llm_h100, get_response_from_llm 
from sklearn.cluster import AgglomerativeClustering
import numpy as np
from utils.model_mapping import llm_model_mapping


SUMMARY_PROMPTS = {
    "detailed": '''
You are an expert technical summarizer. Your task is to analyze the following question and 3 context chunks, then produce a concise summary that:  
1. **Retains all technical terms** (no deletion of keywords, even if niche).  
2. **Directly answers the question** by synthesizing context chunks.  
3. **Prioritizes clarity** while preserving granular details.  

**Question**: {query}  

**Context Chunks**:  
{context}  

**Instructions**:  
- First, analyze the question's intent and identify required technical scope.  
- Extract **all technical keywords** (e.g., methods, metrics, tools, processes) from the chunks.  
- Combine key points into a logical flow that answers the question.  
- Do NOT paraphrase technical terms (use exact wording from context).  
- If conflicting details exist, mention them explicitly.  
- do not remove basic details which directly connected to **Question**

**Example**:  
**Query**: "How does 5G NSA differ from SA deployment?" 
**Summary**: "5G NSA (Non-Standalone) uses LTE core networks for control (eNodeB anchoring), while SA (Standalone) employs a 5G core (gNB-only)."
''',

    "medium": '''You are an expert technical summarizer. Your task is to analyze the following question and 3 context chunks, then produce a concise summary that:  
1. **Retains all technical terms** (no deletion of keywords, even if niche).  
2. **Directly answers the question** by synthesizing context chunks.  
3. **Prioritizes clarity** while preserving granular details.  

**Question**: {query} 

**Context Chunks**:  
{context}    

**Instructions**:  
- First, analyze the question's intent and identify required technical scope.  
- Extract **all technical keywords** (e.g., methods, metrics, tools, processes) from the chunks.  
- Combine key points into a logical flow that answers the question.  
- Do NOT paraphrase technical terms (use exact wording from context).  
- If conflicting details exist, mention them explicitly.  

**Example**:  
**Query**: "How might the implementation of session initiation protocol (SIP) features, as described in two separate references, impact the development of real-time communication protocols?" 
**Summary**: "The implementation of SIP features, such as the support for the callee capabilities and the application of optional header field parameters, could have significant implications for the development of real-time communication protocols. These features might enable more sophisticated call management and negotiation between parties, potentially improving the overall quality of service in real-time communications. For instance, the ability to negotiate caller ID and reject anonymous requests could enhance security and trustworthiness in SIP-based networks. Moreover, the extension to the session initiation protocol for request history information could facilitate more efficient and transparent communication between participants."
''',

    "keywords": '''You are an expert **technical summarizer** with deep domain knowledge. Your task is to analyze the given **question** and **context chunks**, then generate a **concise yet highly detailed summary** that:  

1. **Preserves all technical terms** (Do **not** paraphrase or simplify specialized terminology).  
2. **Directly answers the question** using synthesized insights from context chunks.  
3. **Maintains clarity and logical structure**, ensuring completeness without redundancy.  
4. **Highlights conflicting details explicitly**, if present.  

### **Input Data**  
**Question**: {query}  

**Context Chunks**:  
{context}  

### **Instructions**  
- **Analyze the question's intent** and determine the required **technical scope**.  
- **Extract and retain** all **key technical concepts, methods, algorithms, models, metrics, and tools** mentioned in the context.  
- **Synthesize the key points** into a well-structured summary that **logically answers the question**.  
- **Do NOT paraphrase or replace technical terms** (use exact terminology from the chunks).  
- If **conflicting details exist**, explicitly mention them and provide the most relevant interpretation.  

**Example**:  
**Query**: "How might the implementation of session initiation protocol (SIP) features, as described in two separate references, impact the development of real-time communication protocols?" 
**Summary**: "The implementation of SIP features, such as the support for the callee capabilities and the application of optional header field parameters, could have significant implications for the development of real-time communication protocols. These features might enable more sophisticated call management and negotiation between parties, potentially improving the overall quality of service in real-time communications. For instance, the ability to negotiate caller ID and reject anonymous requests could enhance security and trustworthiness in SIP-based networks. Moreover, the extension to the session initiation protocol for request history information could facilitate more efficient and transparent communication between participants."

''',

    "keywords_last": '''You are an expert **technical summarizer** with deep domain knowledge. Your task is to analyze the given **question** and **context chunks**, then generate a **concise yet highly detailed summary** that:  

1. **Preserves all technical terms** (Do **not** paraphrase or simplify specialized terminology).  
2. **Directly answers the question** using synthesized insights from context chunks.  
3. **Maintains clarity and logical structure**, ensuring completeness without redundancy.  
4. **Highlights conflicting details explicitly**, if present.  

### **Input Data**  
**Question**: {query}  

**Context Chunks**:  
{context}  

### **Instructions**  
- **Analyze the question's intent** and determine the required **technical scope**.  
- **Extract and retain** all **key technical concepts, methods, algorithms, models, metrics, and tools** mentioned in the context.  
- **Synthesize the key points** into a well-structured summary that **logically answers the question**.  
- **Do NOT paraphrase or replace technical terms** (use exact terminology from the chunks).  
- If **conflicting details exist**, explicitly mention them and provide the most relevant interpretation.  
- Build summary framework using question structure as foundation 

**Example**:  
**Query**: "How does the specification of Timer M with a value of 64*T1 at IM CN subsystem elements, UE, and P-CSCF toward a UE impact the synchronization and communication in these environments, considering the role of timers in INVITE request retransmits?" 
**Summary**: "The specification of Timer M with a value of 64*T1 at IM CN subsystem elements, UE, and P-CSCF toward a UE implies a uniform approach to synchronizing communication within these environments. This timer's primary function is to specify the wait time for retransmission of 2xx to INVITE or additional 2xx from other branches of a forked INVITE, highlighting its role in synchronization and communication. However, this does not directly impact the use of split bearers for IMS Signaling, as seen in the QCI and MO values setup."


'''
}
import re

def generate_summary(text, query, summary_type,llm_model,payload):
    """Unified summary generator with type-specific prompts"""
    prompt_template1 = SUMMARY_PROMPTS[summary_type]

    context = "\n\n".join([t for t in text if isinstance(t, str)])
    prompt = prompt_template1.format(context=context, query=query)
    hyperparameter_dict=None
    response = ""

    temp = payload.get("model_parameter").get("temparature")
    top_k = payload.get("model_parameter").get("top-k")
    top_p = payload.get("model_parameter").get("top-p")



    if llm_model in llm_model_mapping: 
        if "deepseek" in llm_model:
            url = llm_model_mapping.get(llm_model)[0]
            limit = llm_model_mapping.get(llm_model)[-1]
            if "137" in url:
                response=get_response_from_llm(url,prompt,llm_model,temp,top_k,top_p)
            else:
                response = get_response_from_llm_h100(url,prompt,llm_model,temp,top_k,top_p)
            print("response is ", response)
            # try:
            #     # retrieved_chunks = response.get("retrieved_chunks", [])
            #     if response:
            #         chunk = response
            #         if isinstance(chunk, dict) and "choices" in chunk and chunk["choices"]:
            #             response = chunk["choices"][0]["message"]["content"]
            #         else:
            #             response = chunk
            #     else:
            #         response = response 
            # except Exception as e:
            #     print(f"Error processing response: {e}")
            #     response = response

            response = re.sub(r"<think>.*?</think>", "", response, flags=re.DOTALL)
            
        else:
            limit = llm_model_mapping.get(llm_model)[-1]
            url = llm_model_mapping.get(llm_model)[0]
            # response = get_response_from_llm_h100(url,prompt,llm_model,temp,top_k,top_p)
            if "137" in url:
                response=get_response_from_llm(url,prompt,llm_model,temp,top_k,top_p)
            else:
                response = get_response_from_llm_h100(url,prompt,llm_model,temp,top_k,top_p)
            print("response is ", response)
            # try:
            #     # retrieved_chunks = response.get("retrieved_chunks", [])
            #     if response:
            #         chunk = response
            #         if isinstance(chunk, dict) and "choices" in chunk and chunk["choices"]:
            #             response = chunk["choices"][0]["message"]["content"]
            #         else:
            #             response = chunk
            #     else:
            #         response = response 
            # except Exception as e:
            #     print(f"Error processing response: {e}")
            #     response = response
    else:
        if "deepseek" in llm_model:
            url = "http://10.174.134.137:32125/api/generate"
            response = get_response_from_llm(url,prompt,llm_model,temp,top_k,top_p)
            
            response = re.sub(r"<think>.*?</think>", "", response, flags=re.DOTALL)
        else:
            url = "http://10.174.134.137:32125/api/generate"
            response = get_response_from_llm(url,prompt,llm_model,temp,top_k,top_p)
    return response
    
    # if llm_model == "llama72":
    #     llm_summary12 = get_response_from_llama3_72b(
    #             prompt,
    #             "llama3.2:3b",
    #             hyperparameter_dict
    #         )
    #     llm_summary12 = llm_summary12['choices'][0]['message']['content']
    #     llm_summary12 = re.sub(r"<think>.*?</think>", "", llm_summary12, flags=re.DOTALL)
    #     return llm_summary12
    # elif llm_model == "qwen32":
    #     feature_temp = 0.2
    #     llm_summary12 = get_response_from_qwen_32b(
    #             prompt,
    #             feature_temp
    #         )
    #     llm_summary12 = llm_summary12['choices'][0]['message']['content']
    #     return llm_summary12

    # else:

    #     return get_response_from_llama3(
    #         finalPrompt=prompt,
    #         model=llm_model,
    #         temperature=0.1, 
    #         seed=42,   
    #     )

def staggered_summarization1(reranked_chunks, query, llm_model,payload):
    """Three-tier summarization pipeline"""
    summarized_output = []

    detailed_chunks = [c["chunk"] for c in reranked_chunks[:2] if c.get("chunk")]
    detailed_summary = generate_summary(detailed_chunks, query, "detailed",llm_model,payload)
    
    summarized_output.append({"chunk": detailed_summary})

    medium_chunks = [c["chunk"] for c in reranked_chunks[2:4]]
    medium_summary = generate_summary(medium_chunks, query, "medium",llm_model, payload)
    summarized_output.append({"chunk": medium_summary})

    keyword_chunks = [c["chunk"] for c in reranked_chunks[4:6]]
    keywords = generate_summary(keyword_chunks, query, "keywords",llm_model, payload)
    summarized_output.append({"chunk": keywords})


    keyword_chunks_last = [c["chunk"] for c in reranked_chunks[6:8]]
    keywords_last = generate_summary(keyword_chunks_last, query, "keywords_last",llm_model, payload)
    summarized_output.append({"chunk": keywords_last})

    keyword_chunks_last = [c["chunk"] for c in reranked_chunks[8:10]]
    keywords_last = generate_summary(keyword_chunks_last, query, "keywords_last",llm_model, payload)
    summarized_output.append({"chunk": keywords_last})

    keyword_chunks_last = [c["chunk"] for c in reranked_chunks[10:12]]
    keywords_last = generate_summary(keyword_chunks_last, query, "keywords_last",llm_model, payload)
    summarized_output.append({"chunk": keywords_last})

    return summarized_output

def staggered_summarization2(reranked_chunks, query,llm_model,payload):
    summarized_output = []

    detailed_chunks = [c["chunk"] for c in reranked_chunks[:2]]
    detailed_summary = generate_summary(detailed_chunks, query, "detailed",llm_model, payload)
    summarized_output.append({"chunk": detailed_summary})

    keyword_chunks = [c["chunk"] for c in reranked_chunks[2:4]]
    keywords = generate_summary(keyword_chunks, query, "detailed",llm_model, payload)
    summarized_output.append({"chunk": keywords})

    return summarized_output


import requests
def fetch_embedding(text):
    payload = {"sentences": [text]}
    response = requests.post(url="http://10.174.134.137:8510/bgelarge", json=payload)
    if response.status_code == 200 and isinstance(response.json(), list):

        data = response.json()
        return np.array(data[0])
    else:
        raise ValueError(f"Failed to get embedding for chunk: {text}")
from sklearn.metrics.pairwise import cosine_distances
def cluster_chunks(reranked_chunks, n_clusters=3):
    """Cluster chunks using cosine similarity with Agglomerative Clustering."""
    embeddings = np.array([fetch_embedding(c["chunk"]) for c in reranked_chunks])

    distance_matrix = cosine_distances(embeddings)

    clustering = AgglomerativeClustering(n_clusters=n_clusters, metric="precomputed", linkage="average")
    labels = clustering.fit_predict(distance_matrix)

    clustered_chunks = {i: [] for i in range(n_clusters)}
    for i, label in enumerate(labels):
        clustered_chunks[label].append(reranked_chunks[i]["chunk"])

    return list(clustered_chunks.values())
