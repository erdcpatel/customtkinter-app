#!/usr/bin/env bash
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# 1. Look for active, local, or parent virtual environment
if [ -n "$VIRTUAL_ENV" ]; then
    :
elif [ -d "$SCRIPT_DIR/.venv" ]; then
    source "$SCRIPT_DIR/.venv/bin/activate"
elif [ -d "$SCRIPT_DIR/venv" ]; then
    source "$SCRIPT_DIR/venv/bin/activate"
elif [ -d "$SCRIPT_DIR/../venv/py311" ]; then
    source "$SCRIPT_DIR/../venv/py311/bin/activate"
elif [ -d "$HOME/workspace/venv/py311" ]; then
    source "$HOME/workspace/venv/py311/bin/activate"
fi

# 2. Check Python executable
if command -v python3 &> /dev/null; then
    PYTHON_CMD=python3
elif command -v python &> /dev/null; then
    PYTHON_CMD=python
else
    echo "Error: Python 3 is required but not found in PATH."
    exit 1
fi

# 3. Launch Application
exec $PYTHON_CMD "$SCRIPT_DIR/main.py" "$@"
