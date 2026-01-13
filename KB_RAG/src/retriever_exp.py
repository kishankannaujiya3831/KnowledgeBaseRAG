import os
import sys
import time
import re
import requests
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from src.ranking import rerank_chunks
from utils.util import *


def get_chunks(db_url, prompt_input, search_method, collection_list, limit):
    url = f"{db_url}/vespa/{search_method}"
    print("url is ", url)
    headers = {
        'Content-Type': 'application/json'
    }
    payload = {
        "collection_list": collection_list,
        "prompt_text": [prompt_input],
        "limit": limit,
    }
    try:
        response = requests.post(url, headers=headers, json=payload, timeout=100)
        if response.status_code != 200:
            print(f"Error: Received status code {response.status_code}")
            print(f"Response content: {response.text}")
            return None
        try:
            response_json = response.json()
            return response_json
        except requests.exceptions.JSONDecodeError as e:
            print(f"JSON decoding failed: {e}")
            print(f"Response content: {response.text}")
            return None
    except requests.exceptions.RequestException as e:
        print(f"Request failed: {e}")
        return None

def get_chunks1(db_url, prompt_input,collection_list, search_method,search_type,limit):
    url = f"{db_url}/vespa/{search_method}"
    print(f"API end point {url}")
    headers = {
        'Content-Type': 'application/json'
    }
    payload = {
        "prompt_text": [prompt_input],
        "collection_list": collection_list,
        "limit": limit,
        "mmr": False,
        "search_type": search_type
        }
    try:
        response = requests.post(url, headers=headers, json=payload, timeout=100)
        # print("response is ", response)
        if response.status_code != 200:
            print(f"Error: Received status code {response.status_code}")
            print(f"Response content: {response.text}")
            return None
        try:
            response_json = response.json()
            return response_json
        except requests.exceptions.JSONDecodeError as e:
            print(f"JSON decoding failed: {e}")
            print(f"Response content: {response.text}")
            return None
    except requests.exceptions.RequestException as e:
        print(f"Request failed: {e}")
        return None


def remove_duplicate_chunks(retrieved_chunks):
    seen_chunks = set()
    unique_chunks = []

    for chunk_data in retrieved_chunks:
        chunk_text = chunk_data["chunk"]  # You can also use "chunk_id" if available
        if chunk_text not in seen_chunks:
            seen_chunks.add(chunk_text)
            unique_chunks.append(chunk_data)
    return unique_chunks


def retriever_exp(payload):
    
    limit = 5
    f1 = f2 = f3 = f4 = f5 = f6 = f7 =f8=f9=f10=f11=f12=f13 = {}
    fetched_chunks = []
    selected_document = payload.get("Document_Category")
    prompt = payload.get("prompt")
    if selected_document and selected_document[0].lower() == "all":
        selected_document = list(selected_schema.keys())
    if len(prompt)==1:
        print("yes1")
        limit = 50
        
    
    for prompt_query in prompt:
        list_for_each_expression = []
        prompt_query = prompt_query.replace('\n', '')
        for item in selected_document:
            if item in selected_schema:
                schema1, db_url, search_method = selected_schema[item]
                if item == "VoLTE ERAB SR Technical Guideline - V3":
                    schema1 = [schema1]
                    f1a = get_chunks1(db_url, prompt_query, schema1,search_method, "semantic_heading_tree",limit)
                    # print("f1a is ",f1a)
                    f2b = get_chunks1(db_url, prompt_query, schema1,search_method, "semantic_chunk_text",limit)

                    f1['prompt_text'] = f1a['prompt_text']
                    f1['retrieved_chunks'] = f1a['responses'][0]['results']
                    f1['retrieved_chunks'].extend(f2b['responses'][0]['results'])
                    f1['total_chunks'] = len(f2b['responses'][0]['results'] + f1a['responses'][0]['results'])

                    for ch in f1['retrieved_chunks']:
                        ch['chunk'] = f"These are topics {ch['heading_tree']} for chunks: {ch['chunk']}"

                    f1["retrieved_chunks"] = remove_duplicate_chunks(f1["retrieved_chunks"])
                    f1["retrieved_chunks"] = sorted(f1["retrieved_chunks"], key=lambda x: x["score"], reverse=True)[:limit]

                    # fetched_chunks.extend(f1["retrieved_chunks"])
                    list_for_each_expression.extend(f1["retrieved_chunks"])
                    print("first ")
                elif item == "Volte Retainability Technical Guideline - V5":
                    schema1 = [schema1]
                    
                    f1a = get_chunks1(db_url, prompt_query, schema1, search_method,"semantic_heading_tree",limit)
                    f2b = get_chunks1(db_url, prompt_query, schema1, search_method, "semantic_chunk_text",limit)
                    
                    f2['prompt_text'] = f1a['prompt_text']
                    f2['retrieved_chunks'] = f1a['responses'][0]['results']
                    f2['retrieved_chunks'].extend(f2b['responses'][0]['results'])
                    f2['total_chunks'] = len(f2b['responses'][0]['results'] + f1a['responses'][0]['results'])

                    for ch in f2['retrieved_chunks']:
                        ch['chunk'] = f"These are topics {ch['heading_tree']} for chunks: {ch['chunk']}"
                    # print("f2 ",f2['retrieved_chunks'])
                    f2["retrieved_chunks"] = remove_duplicate_chunks(f2["retrieved_chunks"])
                    # print("f2[retrieved_chunks is ",f2["retrieved_chunks"])
                    f2["retrieved_chunks"] = sorted(f2["retrieved_chunks"], key=lambda x: x["score"], reverse=True)[:limit]

                    # fetched_chunks.extend(f2["retrieved_chunks"])
                    list_for_each_expression.extend(f2["retrieved_chunks"])
                    print("second")
                elif item == "counter_chunk_processed":
                    schema1 = [schema1]
                    f3 = get_chunks(db_url, prompt_query, search_method, schema1, limit)
                    # fetched_chunks.extend(f3.get('retrieved_chunks', []))
                    list_for_each_expression.extend(f3["retrieved_chunks"])
                    print("third")
                elif item == "parameter_chunk_processed":
                    schema1 = [schema1]
                    f4 = get_chunks(db_url, prompt_query, search_method, schema1, limit)
                    # fetched_chunks.extend(f4.get('retrieved_chunks', []))
                    list_for_each_expression.extend(f4["retrieved_chunks"])
                    print("fourth")
                elif item == "11_VoNR and EPSFB Tuning and Optimization Technical Guideline_25Q1":
                    schema1 = [schema1]
                    f5 = get_chunks(db_url, prompt_query, search_method, schema1, limit)
                    # fetched_chunks.extend(f5.get('retrieved_chunks', []))
                    list_for_each_expression.extend(f5["retrieved_chunks"])
                    print("fifth")
                elif item == "VoLTE Retainability Troubleshooting Guide":
                    schema1 = [schema1]
                    f6 = get_chunks(db_url, prompt_query, search_method, schema1, limit)
                    # fetched_chunks.extend(f6.get('retrieved_chunks', []))
                    list_for_each_expression.extend(f6["retrieved_chunks"])
                    print("sixth")
                elif item == "VOLTE Retainability - for RAG - V5_postprocessed_context_retrieval":
                    schema1 = [schema1]
                    f7 = get_chunks(db_url, prompt_query, search_method, schema1, limit)
                    # fetched_chunks.extend(f7.get('retrieved_chunks', []))
                    list_for_each_expression.extend(f7["retrieved_chunks"])
                    print("seventh")
                elif item == "Gen AI KPI Troubleshooting":
                    schema1 = [schema1]
                    f8 = get_chunks(db_url, prompt_query, search_method, schema1, limit)
                    # fetched_chunks.extend(f7.get('retrieved_chunks', []))
                    list_for_each_expression.extend(f8["retrieved_chunks"])
                    print("eighth")
                
                elif item == "Gen AI KPI Troubleshooting1":
                    schema1 = [schema1]
                    print("yes coming schema1", schema1)
                    f1a = get_chunks1(db_url, prompt_query, schema1, search_method,"semantic_heading_tree",limit)
                    f2b = get_chunks1(db_url, prompt_query, schema1, search_method, "semantic_chunk_text",limit)
                    print("yes coming f1a", f1a)
                    print("yes coming f2b", f2b)
                    f9['prompt_text'] = f1a['prompt_text']
                    f9['retrieved_chunks'] = f1a['responses'][0]['results']
                    f9['retrieved_chunks'].extend(f2b['responses'][0]['results'])
                    f9['total_chunks'] = len(f2b['responses'][0]['results'] + f1a['responses'][0]['results'])

                


                    for ch in f9['retrieved_chunks']:
                        ch['chunk'] = f"These are topics {ch['heading_tree']} for chunks: {ch['chunk']}"
                    # print("f2 ",f2['retrieved_chunks'])
                    f9["retrieved_chunks"] = remove_duplicate_chunks(f9["retrieved_chunks"])
                    # print("f2[retrieved_chunks is ",f2["retrieved_chunks"])
                    f9["retrieved_chunks"] = sorted(f9["retrieved_chunks"], key=lambda x: x["score"], reverse=True)[:limit]

                    # fetched_chunks.extend(f2["retrieved_chunks"])
                    list_for_each_expression.extend(f9["retrieved_chunks"])
                    print("second")
                
                elif item == "chunked_new_dm_data":
                    schema1 = [schema1]
                    print("yes coming")
                    f1a = get_chunks1(db_url, prompt_query, schema1, search_method,"semantic_heading_tree",limit)
                    f2b = get_chunks1(db_url, prompt_query, schema1, search_method, "semantic_chunk_text",limit)
                    
                    f10['prompt_text'] = f1a['prompt_text']
                    f10['retrieved_chunks'] = f1a['responses'][0]['results']
                    f10['retrieved_chunks'].extend(f2b['responses'][0]['results'])
                    f10['total_chunks'] = len(f2b['responses'][0]['results'] + f1a['responses'][0]['results'])

                    f10['retrieved_chunks'].extend(f2b['responses'][0]['results'])
                    f10['total_chunks'] = len(f2b['responses'][0]['results'] + f1a['responses'][0]['results'])



                    for ch in f10['retrieved_chunks']:
                        ch['chunk'] = f"These are topics {ch['heading_tree']} for chunks: {ch['chunk']}"
                    # print("f2 ",f2['retrieved_chunks'])
                    f10["retrieved_chunks"] = remove_duplicate_chunks(f10["retrieved_chunks"])
                    # print("f2[retrieved_chunks is ",f2["retrieved_chunks"])
                    f10["retrieved_chunks"] = sorted(f10["retrieved_chunks"], key=lambda x: x["score"], reverse=True)[:limit]

                    # fetched_chunks.extend(f2["retrieved_chunks"])
                    list_for_each_expression.extend(f10["retrieved_chunks"])
                    print("second")
                
                elif item == "chunked_new_dm_data1":
                    schema1 = [schema1]
                    print("yes coming")
                    f1a = get_chunks1(db_url, prompt_query, schema1, search_method,"semantic_heading_tree",limit)
                    f2b = get_chunks1(db_url, prompt_query, schema1, search_method, "semantic_chunk_text",limit)
                    
                    f10['prompt_text'] = f1a['prompt_text']
                    f10['retrieved_chunks'] = f1a['responses'][0]['results']
                    f10['retrieved_chunks'].extend(f2b['responses'][0]['results'])
                    f10['total_chunks'] = len(f2b['responses'][0]['results'] + f1a['responses'][0]['results'])

                    f10['retrieved_chunks'].extend(f2b['responses'][0]['results'])
                    f10['total_chunks'] = len(f2b['responses'][0]['results'] + f1a['responses'][0]['results'])



                    for ch in f10['retrieved_chunks']:
                        ch['chunk'] = f"These are topics {ch['heading_tree']} for chunks: {ch['chunk']}"
                    # print("f2 ",f2['retrieved_chunks'])
                    f10["retrieved_chunks"] = remove_duplicate_chunks(f10["retrieved_chunks"])
                    # print("f2[retrieved_chunks is ",f2["retrieved_chunks"])
                    f10["retrieved_chunks"] = sorted(f10["retrieved_chunks"], key=lambda x: x["score"], reverse=True)[:limit]

                    # fetched_chunks.extend(f2["retrieved_chunks"])
                    list_for_each_expression.extend(f10["retrieved_chunks"])
                    print("second")



        list_for_each_expression =  {"prompt_text": [prompt_query], "retrieved_chunks" : list_for_each_expression}
        
        if len(prompt)>1:
            # reranked_chunks_for_expression = rerank_chunks(rerank_api_url, list_for_each_expression, limit*len(selected_document))
            reranked_chunks_for_expression = rerank_chunks(rerank_api_url, list_for_each_expression, limit)
        else:
            reranked_chunks_for_expression = rerank_chunks(rerank_api_url, list_for_each_expression, 30)
        fetched_chunks.extend(reranked_chunks_for_expression["retrieved_chunks"])

    fetched_chunks = {"prompt_text":prompt,"retrieved_chunks":fetched_chunks}                           
    return fetched_chunks
        
        