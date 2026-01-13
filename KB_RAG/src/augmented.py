import os
import sys
import time
import re
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))


from utils.model_mapping import llm_model_mapping

# def generate_augmented_prompt(behaviour, user_queries, context_chunks, instruction, limit):
#     retrieved_chunks = context_chunks.get("retrieved_chunks", [])
#     print("retrieved_chunks:", retrieved_chunks)

#     if not isinstance(user_queries, list):
#         raise ValueError("user_queries should be a list of queries.")

#     total_chunks = len(retrieved_chunks)
#     print("Total retrieved chunks:", total_chunks)


#     prompt_sections = []
#     start = 0

#     for i, query in enumerate(user_queries):
#         end = start + limit
#         chunks_for_query = retrieved_chunks[start:end]
#         start = end  # move the window
        
#         only_chunks = [chunk_info.get("chunk") for chunk_info in chunks_for_query if chunk_info.get("chunk")]
#         formatted_chunks = "\n".join([f"- {chunk}" for chunk in only_chunks])

#         section = f"User Query {i+1}: {query}\nChunks:\n{formatted_chunks}\n"
#         prompt_sections.append(section)

#     # Final augmented prompt
#     joined_prompt = behaviour + "\n\n" + "\n\n".join(prompt_sections) + "\nInstructions:\n" + instruction

#     return joined_prompt, prompt_sections

def generate_augmented_prompt(behaviour, user_queries, context_chunks, instruction, limit,llm_model):
    retrieved_chunks = context_chunks.get("retrieved_chunks", [])
    # print("retrieved_chunks:", retrieved_chunks)

    retrieved_chunks = context_chunks.get("retrieved_chunks", [])
    print("retrieved_chunks is ",retrieved_chunks)
    only_chunks = [chunk_info.get("chunk") for chunk_info in retrieved_chunks if chunk_info.get("chunk")]
    chunks = "-"
    for chunk in only_chunks:
        chunks += chunk
        chunks += "\n\n-"
    # augmented_prompt = prompt_template.format(context=chunks, query=user_query,instruction=instruction)

    # if not isinstance(user_queries, list):
    #     raise ValueError("user_queries should be a list of queries.")

    # total_chunks = len(retrieved_chunks)
    # print("Total retrieved chunks:", total_chunks)
    # print("llm_model is ",llm_model)
    # print("llm_model_mapping.get(llm_model)[-1] ", llm_model_mapping.get(llm_model)[-1])
    # if total_chunks > llm_model_mapping.get(llm_model)[-1]:
    #     limit = llm_model_mapping.get(llm_model)[-1]
    # else:
    #     limit = total_chunks
    # prompt_sections = []
    # start = 0
    # print("limit is ",limit)
    # for i, query in enumerate(user_queries):
    #     end = start + limit
    #     chunks_for_query = retrieved_chunks[start:end]
    #     start = end  # move the window

    #     only_contents = []
    #     only_fallback_chunks = []

    #     for chunk_info in chunks_for_query:
    #         try:
    #             chunk = chunk_info.get("chunk", {})
    #             if isinstance(chunk, dict) and "choices" in chunk and chunk["choices"]:
    #                 content = chunk["choices"][0]["message"]["content"]
    #                 only_contents.append(content)
    #             else:
    #                 raise ValueError("Invalid structured chunk")
    #         except Exception:
    #             fallback_chunk = chunk_info.get("chunk")
    #             if fallback_chunk:
    #                 only_fallback_chunks.append(str(fallback_chunk))

        
    #     formatted_chunks = "\n".join([f"- {c}" for c in only_contents + only_fallback_chunks])

    #     section = f"User Query {i+1}: {query}\nChunks:\n{formatted_chunks}\n"
    #     prompt_sections.append(section)

    
    # joined_prompt = behaviour + "\n\n" + "\n\n".join(prompt_sections) + "\nInstructions:\n" + instruction

    joined_prompt = behaviour + "\n\nUSER QUERIES: \n"+ "\n".join(user_queries) +"\n\nCHUNKS: \n" + chunks + "\nINSTRUCTIONS:\n" + instruction
    return joined_prompt, chunks
