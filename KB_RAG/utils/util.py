PHOENIX_HOST = '10.174.134.110'
PHOENIX_PORT = '6006'
limit = 5

selected_schema = {
                    "Volte Retainability Technical Guideline - V5": ["te_doc6_v35", "http://10.174.134.196:5555", "densevector_search_te2"],
                    "counter_chunk_processed": ["def_doc2", "http://10.174.134.110:5555", "densevector_dynamic_doc_list_search"],
                    "parameter_chunk_processed": ["def_doc1", "http://10.174.134.110:5555", "densevector_dynamic_doc_list_search"],
                    "11_VoNR and EPSFB Tuning and Optimization Technical Guideline_25Q1": ["scu_doc2", "http://10.174.134.110:5555", "densevector_dynamic_doc_list_search"],
                    "VoLTE Retainability Troubleshooting Guide": ["volte_doc_v33", "http://10.174.134.196:5555", "densevector_dynamic_doc_list_search"],
                    "VOLTE Retainability - for RAG - V5_postprocessed_context_retrieval": ["volte_doc_v34", "http://10.174.134.196:5555", "densevector_dynamic_doc_list_search"],
                    "Gen AI KPI Troubleshooting1": ["kpi_t_v5", "http://10.174.134.196:5555", "densevector_search_te2"],
                    "chunked_new_dm_data": ["dm_t_v6", "http://10.174.134.196:5555", "densevector_search_te2"],
                    "chunked_new_dm_data1": ["dm_t_v8", "http://10.174.134.196:5555", "densevector_search_te2"]
                }

RE_RANKED_CHUNK_LIMIT = 30
rerank_api_url = "http://10.174.134.137:5556/rerank_and_dedup"

