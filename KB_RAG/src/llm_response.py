import os
import sys
import time
import re
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))


from utils.model_mapping import llm_model_mapping
from src.cns_llm_api import get_response_from_llm_h100, get_response_from_llm 


def get_response(augmented_prompt,llm_model,payload):

    temp = payload.get("model_parameter").get("temparature")
    top_k = payload.get("model_parameter").get("top-k")
    top_p = payload.get("model_parameter").get("top-p")


    if llm_model in llm_model_mapping: 
        if "deepseek" in llm_model:
            url = llm_model_mapping.get(llm_model)[0]
            limit = llm_model_mapping.get(llm_model)[-1]
            if "137" in url:
                response=get_response_from_llm(url,augmented_prompt,llm_model,temp,top_k,top_p)
            else:
                response = get_response_from_llm_h100(url,augmented_prompt,llm_model,temp,top_k,top_p)
            
            
            try:
                retrieved_chunks = response.get("retrieved_chunks", [])
                if retrieved_chunks:
                    chunk_info = retrieved_chunks[0]
                    chunk = chunk_info.get("chunk", {})
                    if isinstance(chunk, dict) and "choices" in chunk and chunk["choices"]:
                        response = chunk["choices"][0]["message"]["content"]
                    else:
                        response = chunk
                else:
                    response = response 
            except Exception as e:
                print(f"Error processing response: {e}")
                response = response
            # response = response['choices'][0]['message']['content']

            # response = re.sub(r"<think>.*?</think>", "", response, flags=re.DOTALL)
        
        else:
            print("okay yes")
            limit = llm_model_mapping.get(llm_model)[-1]
            url = llm_model_mapping.get(llm_model)[0]
            print("limit hai ", limit)
            print("url hai ", url)
            if "137" in url:
                response=get_response_from_llm(url,augmented_prompt,llm_model,temp,top_k,top_p)
            else:
                
                response = get_response_from_llm_h100(url,augmented_prompt,llm_model,temp,top_k,top_p)
            # response = response['choices'][0]['message']['content']

            try:
                retrieved_chunks = response.get("retrieved_chunks", [])
                if retrieved_chunks:
                    chunk_info = retrieved_chunks[0]
                    chunk = chunk_info.get("chunk", {})
                    if isinstance(chunk, dict) and "choices" in chunk and chunk["choices"]:
                        response = chunk["choices"][0]["message"]["content"]
                    else:
                        response = chunk
                else:
                    response = response 
            except Exception as e:
                print(f"Error processing response: {e}")
                response = response
    else:
        if "deepseek" in llm_model:
            url = "http://10.174.134.137:32125/api/generate"
            response = get_response_from_llm(url,augmented_prompt,llm_model,temp,top_k,top_p)
            
            # response = re.sub(r"<think>.*?</think>", "", response, flags=re.DOTALL)
        else:
            url = "http://10.174.134.137:32125/api/generate"
            # print("augmented_prompt is ", augmented_prompt)
            response = get_response_from_llm(url,augmented_prompt,llm_model,temp,top_k,top_p)
            print("response is ",response)
    return response
    