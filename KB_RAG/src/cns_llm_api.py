import requests
import json
import urllib3
import os
import sys
import time
import re
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))



def get_response_from_llm(url,prompt,llm_model,temp,top_k,top_p):

    seed = 42
    repeatPenalty = 1.1 
    payload = json.dumps({
        "model": llm_model,
        "prompt": prompt,
        "options": {
        "temperature": temp,
        "seed": seed,
        "topK": top_k,
        "repeatPenalty": repeatPenalty},
        "stream": False,
        "keep_alive": "5m"
    })
    headers = {
    'Content-Type': 'application/json'
    }
    try:
        response = requests.request("POST", url, headers=headers, data=payload)
        response.raise_for_status()  # This will raise an HTTPError if the HTTP request returned an unsuccessful status code
        response_text = response.json()['response']
        return response_text
    except requests.exceptions.HTTPError as http_err:
        print(f"HTTP error occurred: {http_err}")  # HTTP error
    except Exception as err:
        print(f"An error occurred: {err}")  # Other errors
    return None


def get_response_from_llm_h100(url,prompt,llm_model,temp,top_k,top_p):
    urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

    # url = "https://cognitive-solution-model-service.internal.ericsson.com/llmresponse/"
    
    payload_dict = {
        "model": llm_model,
        "messages": [
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": prompt}
        ],
        "temperature": temp,
        "top_p": top_p,
        "top_k": top_k,
        "seed":42
    }
    headers = {"Content-Type": "application/json"}
    try:
        response = requests.post(url, headers=headers, data=json.dumps(payload_dict), verify=False, timeout=1800)
        response.raise_for_status()
        print("Response:", response.json())
        
        # print("Response:", response.json().get("response", "No 'response' field found."))
        return response.json()
    except requests.exceptions.HTTPError as http_err:
        print(f"HTTP Error: {http_err}")
        print("Response content:", response.text)
    except Exception as e:
        print("Other error:", e)


