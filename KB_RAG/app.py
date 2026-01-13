import os
import sys
import time
import re
from openinference.semconv.resource import ResourceAttributes
from opentelemetry import trace
from opentelemetry.trace import Status, StatusCode
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from phoenix.config import get_env_host, get_env_port
from openinference.semconv.trace import OpenInferenceSpanKindValues, SpanAttributes
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from typing import List, Dict, Any, Optional
from routing_exp import routing_exp
from routing_prod import routing_prod

class MainProcessor:
    def __init__(self, payload: Dict[str, Any]):
        self.payload = payload
        self.behaviour: Optional[str] = payload.get("behaviour", "")
        self.prompt: Optional[str] = payload.get("prompt", "")
        self.instructions: str = payload.get("instructions", "")
        self.model_parameter: Dict[str, Any] = payload.get("model_parameter", {})
        self.document_category: List[str] = payload.get("Document_Category", ["ALL"])
        self.domain_category: str = payload.get("domain_category", "")
        self.stagger: str = payload.get("stagger", "NO")
        self.stagger_model: str = payload.get("stagger_model", "llama3.2:3b")
        self.mode: str = payload.get("mode", "NO")
        self.module_name: str = payload.get("module_name", "NO")
        self.module_version: str = payload.get("module_version", "v1")

    def remove_duplicates(self) -> List[Dict[str, Any]]:
        seen = set()
        unique_chunks = []
        for chunk in self.payload.get("retrieved_chunks", []):
            chunk_text = chunk.get("chunk")
            if chunk_text and chunk_text not in seen:
                unique_chunks.append(chunk)
                seen.add(chunk_text)
        return unique_chunks

    def to_dict(self) -> Dict[str, Any]:
        return {
            "behaviour": self.behaviour,
            "prompt": self.prompt,
            "instructions": self.instructions,
            "model_parameter": self.model_parameter,
            "Document_Category": self.document_category,
            "domain_category": self.domain_category,
            "stagger": self.stagger,
            "stagger_model": self.stagger_model,
            "mode":self.mode,
            "module_name": self.module_name,
            "module_version": self.module_version
        }


def api_file(payload: Dict[str, Any]) -> Dict[str, Any]:
    processor = MainProcessor(payload)
    
    data = processor.to_dict()
    mode = data.get("mode")
    # if mode.lower() == "experiment":
    #     response = routing_exp(data)
    # else:
    response = routing_prod(data)
    
    return response
    
    









    
