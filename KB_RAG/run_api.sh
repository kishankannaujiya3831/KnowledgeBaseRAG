#!/bin/bash

# Path to your virtual environment
VENV_PATH="/home/EKRAUMJ/local_llm/myEnv"

# Application directory and app module
APP_PATH="/home/EKRAUMJ/v7_vespa_rag/VoNR_RAG/KB_RAG"
APP_MODULE="api:app"  # FastAPI app instance

# Port and host configuration
HOST="0.0.0.0"
PORT="8092"

# Number of workers (adjust based on CPU cores)
WORKERS=4

# Log directory and file paths
LOG_DIR="$APP_PATH/logs"
mkdir -p "$LOG_DIR"  # Ensure log directory exists

ACCESS_LOG="$LOG_DIR/access.log"
ERROR_LOG="$LOG_DIR/error.log"

# Optional: clear logs on startup
: > "$ACCESS_LOG"
: > "$ERROR_LOG"

# Activate the virtual environment
source "$VENV_PATH/bin/activate"

# Navigate to the application directory
cd "$APP_PATH" || exit 1

# Run FastAPI app with Gunicorn using Uvicorn workers
gunicorn "$APP_MODULE" \
  --workers "$WORKERS" \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind "$HOST:$PORT" \
  --access-logfile "$ACCESS_LOG" \
  --error-logfile "$ERROR_LOG" \
  --timeout 1800 &  # 30 minutes timeout

# Store the Gunicorn process PID
PID=$!
echo $PID > "$LOG_DIR/gunicorn_pid.txt"

# Optional: deactivate virtual environment (not required if script ends here)
deactivate
