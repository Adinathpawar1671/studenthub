#!/usr/bin/env bash
cd "$(dirname "$0")"

echo "==================================================="
echo "      Launching StudentHub Digital Notice Board"
echo "==================================================="

if ! command -v python3 &> /dev/null; then
    echo "[ERROR] python3 could not be found. Please install Python 3.8+."
    exit 1
fi

python3 run.py
