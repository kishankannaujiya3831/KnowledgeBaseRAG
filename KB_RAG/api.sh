#!/bin/bash

# Activate the virtual environment
source /home/EKRAUMJ/local_llm/myEnv/bin/activate

# Run the Python script with nohup, discard all output, and run in background
nohup python /home/EKRAUMJ/v7_vespa_rag/VoNR_RAG/KB_RAG/api.py > /dev/null 2>&1 &
