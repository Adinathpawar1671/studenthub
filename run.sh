#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"

echo "==================================================="
echo "      Launching StudentHub Digital Notice Board"
echo "==================================================="

if [ -x "backend/.venv/bin/python" ]; then
    PYTHON_BIN="backend/.venv/bin/python"
elif [ -x ".venv/bin/python" ]; then
    PYTHON_BIN=".venv/bin/python"
elif command -v python3 &> /dev/null; then
    PYTHON_BIN="python3"
else
    echo "[ERROR] python3 could not be found. Please install Python 3.11+."
    exit 1
fi

"$PYTHON_BIN" run.py
