import requests
import json
import sys
sys.path.append("/home/EKRAUMJ/v7_vespa_rag/VoNR_RAG/KB_RAG")

def rerank_chunks(rerank_api_url, retrieval_api_response, top_k):
    # Prepare the payload with the retrieval response and top_k
    # print("top_k is from re-rank",top_k)
    payload = {
        "retrieval_api_response": retrieval_api_response,
        "top_k": top_k
    }
    # print("rerank_api_url ",rerank_api_url)
    # print("retrieval_api_response.get ",len(retrieval_api_response.get("retrieved_chunks")))
    # Send the POST request to the /rerank endpoint
    try:
        response = requests.post(rerank_api_url, json=payload)
        
        # Check if the response is successful
        if response.status_code == 200:
            return response.json()  # Return the JSON response from the API
        else:
            return {"error": f"Failed to rerank chunks. Status code: {response.status_code}"}

    except requests.exceptions.RequestException as e:
        return {"error": f"Request failed: {str(e)}"}



def get_chunks(db_url, prompt_input, search_method, collection_list, limit):
    url = f"{db_url}/vespa/{search_method}"
    print("url is ", url)
    # print(f"API end point {url}")
    headers = {
        'Content-Type': 'application/json'
    }
    # print("collection_list ",collection_list)
    payload = {
        "collection_list": collection_list,
        "prompt_text": [prompt_input],
        "limit": limit,
    }
    # print(f"header :: {headers} \npayload :: {payload}")
    try:
        response = requests.post(url, headers=headers, json=payload, timeout=100)
        # print(f'Response status : {response.status_code}\n')
        
        # Check if the response is successful
        if response.status_code != 200:
            print(f"Error: Received status code {response.status_code}")
            print(f"Response content: {response.text}")
            return None

        try:
            response_json = response.json()
            # print(response_json)
            return response_json
        except requests.exceptions.JSONDecodeError as e:
            print(f"JSON decoding failed: {e}")
            print(f"Response content: {response.text}")
            return None
    except requests.exceptions.RequestException as e:
        print(f"Request failed: {e}")
        return None



if __name__ == "__main__":
    # Retrieve API Response
    # from retrieval_module.get_context import find_chunks

    # db_url = "http://10.174.134.110:5555"
    db_url = "http://10.174.134.110:5555"
    prompt_input = "What activities can be considered to improve VoNR Accessibility?"
    search_method = "densevector_dynamic_doc_list_search"
    collection = "guide_doc4"
    limit = 3
    mmr_hits = 10
    mmr_value = False
    schema1 = ["def_doc2"]
    # response = find_chunks(db_url=db_url,
    #         prompt_input=prompt_input,
    #         search_method=search_method,
    #         collection=collection,
    #         limit=limit,
    #         mmr_hits=mmr_hits,
    #         mmr_value=mmr_value
    #         )
    response = get_chunks(db_url, prompt_input, search_method, schema1, limit)
    
    print(response)

    # Example usage:
    rerank_api_url = "http://10.174.134.137:5556/rerank"

    # Call the rerank_chunks function
    result = rerank_chunks(rerank_api_url, response, top_k=3)

    # Print the result
    # print(json.dumps(result, indent=4))
