#!/bin/bash
# Activate the virtual environment
# Usage: source activate_venv.sh

if [ -d ".venv" ]; then
    source .venv/bin/activate
    echo "✓ Virtual environment activated"
    echo "Python version: $(python --version)"
    echo "Location: $(which python)"
else
    echo "✗ Virtual environment not found. Run setup first:"
    echo "  python3 -m venv .venv"
    echo "  .venv/bin/pip install -r requirements.txt"
fi

