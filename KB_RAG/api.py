from fastapi import FastAPI, Request, HTTPException
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from enum import Enum
import uvicorn
from app import api_file

app = FastAPI(title="RAG API", description="Inference API for telecom domain QnA", version="1.0")

# Enums for dropdown values in Swagger UI
class DomainCategory(str, Enum):
    RCA = "RCA"
    Recommendation = "Recommendation"

class Mode(str, Enum):
    production = "production"
    experiment = "experiment"

class ModuleName(str, Enum):
    RCA_Experiment_inference = "RCA_Experiment_inference"
    RCA_Experiment_keyword = "RCA_Experiment_keyword"
    RCA_recommendation = "RCA_recommendation"


class DocumentCategoryEnum(str, Enum):
    Volte_Retainability_Technical_Guideline_V5 = "Volte Retainability Technical Guideline - V5"
    counter_chunk_processed = "counter_chunk_processed"
    parameter_chunk_processed = "parameter_chunk_processed"
    VoNR_EPSFB_Tuning_Optimization_TG_25Q1 = "11_VoNR and EPSFB Tuning and Optimization Technical Guideline_25Q1"
    VoLTE_Retainability_Troubleshooting_Guide = "VoLTE Retainability Troubleshooting Guide"
    VOLTE_Retainability_RAG_V5_postprocessed = "VOLTE Retainability - for RAG - V5_postprocessed_context_retrieval"
    Gen_AI_KPI_Troubleshooting = "Gen AI KPI Troubleshooting"
    Gen_AI_KPI_Troubleshooting1 = "Gen AI KPI Troubleshooting1"
    chunked_new_dm_data = "chunked_new_dm_data"
    chunked_new_dm_data1 = "chunked_new_dm_data1"
    ALL = "ALL"  # Optional: allow "ALL" as a wildcard option

class AvailableModels(str, Enum):
    llama33_70b_q8 = "llama33_70b_f8"
    deepseek_32b = "deepseek-ai/DeepSeek-R1-Distill-Qwen-32B"
    deepseek_8b = "deepseek-r1:8b"
    deepseek_14b = "deepseek-r1:14b"
    deepseek_32b_v2 = "deepseek-r1:32b"
    llama3_3b = "llama3.2:3b"
    llama3_1b = "llama3.2:1b"
    llama4_scout = "llama4:scout"
    llama3_instruct = "llama3:instruct"
    phi4_latest = "phi4-reasoning:latest"
    gemma3_27b = "gemma3:27b"
    llama3_vision = "llama3.2-vision:latest"
    gemma3_12b = "gemma3:12b"
    deepseek_latest = "deepseek-r1:latest"
    qwen2_5_32b = "qwen2.5:32b"
    llama3_latest = "llama3:latest"
    llama3_1_latest = "llama3.1:latest"
    nexusraven_latest = "nexusraven:latest"
    phi3_latest = "phi3:latest"
    llama3_8b = "llama3:8b"

# Input model with constraints and example
class QueryRequest(BaseModel):
    behaviour: str = Field(..., example="you are telecom expert")
    prompt: List[str] = Field(..., example=["what is vonr retainability ?"])
    instructions: str = Field(default="", example="")
    model_parameter: Dict[str, Any] = Field(
        default_factory=dict,
        example={
            "model": "llama3.2:3b",
            "temparature": 0.3,
            "top-k": 40,
            "top-p": 0.9
        }
    )
    Document_Category: List[DocumentCategoryEnum] = Field(default_factory=lambda: [DocumentCategoryEnum.ALL])
    domain_category: DomainCategory
    stagger: str = Field(default="NO", example="Yes")
    stagger_model: AvailableModels = Field(default=AvailableModels.llama3_3b)
    mode: Mode
    module_name: ModuleName
    module_version: str = Field(..., example="v1")


from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder
from starlette.status import HTTP_422_UNPROCESSABLE_ENTITY
from pydantic.error_wrappers import ValidationError

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    errors = exc.errors()
    detailed_errors = []
    for err in errors:
        loc = " -> ".join(str(e) for e in err["loc"])
        msg = err["msg"]
        error_type = err["type"]

        # Handle enum errors with a better message
        if error_type == "type_error.enum":
            allowed_values = ""
            if "ctx" in err and "enum_values" in err["ctx"]:
                allowed_values = ", ".join([f"'{val}'" for val in err["ctx"]["enum_values"]])
                msg = f"Invalid value for '{loc}'. Allowed values are: {allowed_values}"

        detailed_errors.append(f"Error at '{loc}': {msg}")

    return JSONResponse(
        status_code=HTTP_422_UNPROCESSABLE_ENTITY,
        content=jsonable_encoder({
            "status": "error",
            "message": "Invalid request payload",
            "details": detailed_errors
        }),
    )

@app.post("/query", summary="Query API for Telecom Expert System")
async def query_nr_append3_parent(payload: QueryRequest):
    if not payload.prompt:
        raise HTTPException(status_code=400, detail="Prompt is required.")

    feature = {
        "behaviour": payload.behaviour,
        "prompt": payload.prompt,
        "instructions": payload.instructions,
        "model_parameter": payload.model_parameter,
        "Document_Category": payload.Document_Category,
        "domain_category": payload.domain_category,
        "stagger": payload.stagger,
        "stagger_model": payload.stagger_model,
        "mode": payload.mode,
        "module_name": payload.module_name,
        "module_version": payload.module_version
    }

    response = api_file(feature)
    return {"response": response}

@app.get("/shutdown", summary="Shutdown the Server")
async def shutdown(request: Request):
    print("Shutting down server")
    shutdown_func = request.scope.get("fastapi_shutdown")
    if shutdown_func:
        await shutdown_func()
    return {"message": "Server shutting down..."}

# For running directly
if __name__ == "__main__":
    uvicorn.run("api:app", host="0.0.0.0", port=8092, reload=True)

