def retriever(payload):
    f1 = f2 = f3 = f4 = f5 = f6 = f7 =f8=f9=f10=f11=f12=f13 = {}
    fetched_chunks = []
    if selected_document and selected_document[0].lower() == "all":
        selected_document = list(selected_schema.keys())
    
    for item in selected_document:
        if item in selected_schema:
            schema1, db_url, search_method = selected_schema[item]
            
            if item == "VoLTE ERAB SR Technical Guideline - V3":
                schema1 = [schema1]
                f1a = get_chunks1(db_url, prompt, schema1,search_method, "semantic_heading_tree")
                
                f2b = get_chunks1(db_url, prompt, schema1,search_method, "semantic_chunk_text")

                f1['prompt_text'] = f1a['prompt_text']
                f1['retrieved_chunks'] = f1a['responses'][0]['results']
                f1['retrieved_chunks'].extend(f2b['responses'][0]['results'])
                f1['total_chunks'] = len(f2b['responses'][0]['results'] + f1a['responses'][0]['results'])

                for ch in f1['retrieved_chunks']:
                    ch['chunk'] = f"These are topics {ch['heading_tree']} for chunks: {ch['chunk']}"

                f1["retrieved_chunks"] = remove_duplicate_chunks(f1["retrieved_chunks"])
                f1["retrieved_chunks"] = sorted(f1["retrieved_chunks"], key=lambda x: x["score"], reverse=True)[:3]

                fetched_chunks.extend(f1["retrieved_chunks"])

                print("first ")
            elif item == "Volte Retainability Technical Guideline - V3":
                print("coming")
                schema1 = [schema1]
                f1a = get_chunks1(db_url, prompt, schema1, search_method,"semantic_heading_tree")
                f2b = get_chunks1(db_url, prompt, schema1, search_method, "semantic_chunk_text")

                f2['prompt_text'] = f1a['prompt_text']
                f2['retrieved_chunks'] = f1a['responses'][0]['results']
                f2['retrieved_chunks'].extend(f2b['responses'][0]['results'])
                f2['total_chunks'] = len(f2b['responses'][0]['results'] + f1a['responses'][0]['results'])

                for ch in f2['retrieved_chunks']:
                    ch['chunk'] = f"These are topics {ch['heading_tree']} for chunks: {ch['chunk']}"

                f2["retrieved_chunks"] = remove_duplicate_chunks(f2["retrieved_chunks"])
                f2["retrieved_chunks"] = sorted(f2["retrieved_chunks"], key=lambda x: x["score"], reverse=True)[:3]

                fetched_chunks.extend(f2["retrieved_chunks"])
                print("second")
            elif item == "counter_chunk_processed":
                schema1 = [schema1]
                f3 = get_chunks(db_url, prompt, search_method, schema1, limit)
                fetched_chunks.extend(f3.get('retrieved_chunks', []))
                print("third")

            elif item == "parameter_chunk_processed":
                schema1 = [schema1]
                f4 = get_chunks(db_url, prompt, search_method, schema1, limit)
                fetched_chunks.extend(f4.get('retrieved_chunks', []))
                print("fourth")

            elif item == "11_VoNR and EPSFB Tuning and Optimization Technical Guideline_25Q1":
                schema1 = [schema1]
                f5 = get_chunks(db_url, prompt, search_method, schema1, limit)
                fetched_chunks.extend(f5.get('retrieved_chunks', []))
                print("fifth")

            elif item == "VoLTE Retainability Troubleshooting Guide - 20250414 3_postprocessed_context_retrieval":
                schema1 = [schema1]
                f6 = get_chunks(db_url, prompt, search_method, schema1, limit)
                fetched_chunks.extend(f6.get('retrieved_chunks', []))
                print("sixth")

            elif item == "VOLTE Retainability - for RAG - V3_postprocessed_context_retrieval":
                
                schema1 = [schema1]
                f7 = get_chunks(db_url, prompt, search_method, schema1, limit)
                fetched_chunks.extend(f7.get('retrieved_chunks', []))
                print("seventh")
            elif item == "Gen AI KPI Troubleshooting":
                schema1 = [schema1]
                f8 = get_chunks(db_url, prompt, search_method, schema1, limit)
                fetched_chunks.extend(f8.get('retrieved_chunks', []))
                print("eight")
    fetched_chunks = {"prompt_text":[prompt_query],"retrieved_chunks":fetched_chunks}
    return fetched_chunks

    

