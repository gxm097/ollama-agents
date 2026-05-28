#!/bin/bash

PROJECT_DIR="/home/gavin/Projects/ollama-agents"
VENV_PYTHON="$PROJECT_DIR/venv/bin/python"

cd "$PROJECT_DIR" || exit 1
"$VENV_PYTHON" -m agents.simple_agent
