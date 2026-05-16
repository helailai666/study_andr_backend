#!/bin/bash
echo "Starting FastAPI Backend Server..."
uvicorn main:app --reload --host 0.0.0.0 --port 8000

