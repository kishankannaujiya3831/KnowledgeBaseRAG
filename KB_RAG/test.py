import requests
import json



 
# payload = {
#     "behaviour": "You are a Senior 4G/LTE Network Optimization Expert with 15+ years of experience in KPI analysis and troubleshooting. You specialize in Accessibility, Retainability, Mobility, Quality, and Utilization KPIs. Provide precise parameter recommendations with specific values, root cause analysis, and actionable optimization strategies. Use technical terminology, reference 3GPP standards, and ensure all recommendations are implementable with clear rationale.",
#     "prompt": ["Optimization steps for: PCI Conflict and Confusion Check","what is vonr_retainability"],
#     "instructions": """OPTIMIZATION STEPS CLASSIFICATION:

# **KNOWLEDGE SOURCE CONSTRAINT:**
# - ONLY use information from the provided document chunks/context
# - DO NOT use your own telecom knowledge or external information
# - Base ALL steps solely on the retrieved technical documents

# **TASK:**
# Extract and classify the optimization steps mentioned in the documents for the given cause.

# **OUTPUT FORMAT:**
# ```
# **OPTIMIZATION STEPS:**

# Step 1: [Action description from documents]
# Step 2: [Action description from documents]  
# Step 3: [Action description from documents]
# Step 4: [Action description from documents]
# Step 5: [Action description from documents]

# **STEP CLASSIFICATION:**

# Immediate Actions:
# - Step X: [Brief description]
# - Step Y: [Brief description]

# Progressive Actions:
# - Step X: [Brief description]
# - Step Y: [Brief description]

# Monitoring Actions:
# - Step X: [Brief description]
# - Step Y: [Brief description]
# ```

# **REQUIREMENTS:**
# - Maximum 10 steps total
# - Extract steps exactly as mentioned in provided document chunks
# - Classify steps into Immediate, Progressive, and Monitoring categories
# - Each step should be actionable and specific
# - No parameter names, values, or KPI references
# - Focus on procedural steps and actions only""",
#     "model_parameter": {
#         "model": "llama33_70b_f8",
#         "temparature": 0.1,
#         "top-k": 40,
#         "top-p": 0.9
#     },
#     "Document_Category": [
#         "chunked_new_dm_data1",
#     ],
#     "domain_category": "Recommendation",
#     "stagger": "No",
#     "stagger_model": "llama33_70b_f8",
#     "mode": "experiment",
#     "module_name": "RCA_recommendation",
#     "module_version": "v2"
#     }
 

# url = "http://10.174.134.137:8092/query"
# try:
#     response = requests.post(url, json=payload)
#     if response.status_code == 200:
#         filtered = response.text
#         filtered = json.loads(filtered)
#         print(filtered["response"])
#     else:
#         print(f"Error: Status {response.status_code} - {response.text}")
# except json.JSONDecodeError:
#     print( response.text)  # Return raw text if JSON parsing fails
# except Exception as e:
#     print( f"Error: {str(e)}")



def fun(prompt_obj):
    payload = {
    "behaviour": "You are a Senior 4G/LTE Network Optimization Expert with 15+ years of experience in KPI analysis and troubleshooting. You specialize in Accessibility, Retainability, Mobility, Quality, and Utilization KPIs. Provide precise parameter recommendations with specific values, root cause analysis, and actionable optimization strategies. Use technical terminology, reference 3GPP standards, and ensure all recommendations are implementable with clear rationale.",
    "prompt": [prompt_obj],
    "instructions":
    """
    **REQUIREMENTS:**
    - Only provide me counter and paramater name list if there is any counter and parameter name present 
    - Extract steps exactly as mentioned in provided document chunks
    **few shot example**
        CM: param1, param2; PM: ; KPI: kpi1 
    """,
    "model_parameter": {
        "model": "llama3.2:3b",
        "temparature": 0.1,
        "top-k": 40,
        "top-p": 0.9
    },
    "Document_Category": [
        "counter_chunk_processed","parameter_chunk_processed"
    ],
    "domain_category": "Recommendation",
    "stagger": "No",
    "stagger_model": "llama33_70b_f8",
    "mode": "experiment",
    "module_name": "RCA_recommendation",
    "module_version": "v2"
    }
        
    url = "http://10.174.134.137:8092/query"
    try:
        response = requests.post(url, json=payload)
        if response.status_code == 200:
            filtered = response.text
            filtered = json.loads(filtered)
            print(filtered["response"])
        else:
            print(f"Error: Status {response.status_code} - {response.text}")
    except json.JSONDecodeError:
        print( response.text)  # Return raw text if JSON parsing fails
    except Exception as e:
        print( f"Error: {str(e)}")


prompt = '''
To reduce such drops and optimize the overshooting cell, it is recommended to reduce the cell coverage footprint. This can be achieved either by physical optimization or adjusting the CRS power. Physical optimization is performed by increasing the tilt of the cell. Changing electrical tilt is preferred and cost-effective way for such physical optimization. However, before suggesting any increase in the electrical tilt, it is important to check if CRS gain used for the cell. If the CRS gain, greater than 0, is used for the cell, then the coverage footprint of the cell can be reduced by setting CRS gain to 0. If CRS gain is not used i.e. set to 0, then increasing the electrical tilt can be recommended. Existing crsGain of CELL_1 is 0. Therefore, to reduce the coverage footprint of the cell, it is recommended to increase the electrical tilt if it is within the permissible limit i.e after increasing the tilt, the value of parameter electrical tilt is less than max tilt.
In this case the value of parameter electricaltilt is set to 20 i.e. 2 degrees. It is recommended to increase this value from 2 to 4 to reduce the coverage footprint of this cell.
'''
fun(prompt)