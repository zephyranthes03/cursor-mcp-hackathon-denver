#!/bin/bash
# Quick script to run tests with venv

# Activate virtual environment and run tests
source .venv/bin/activate
pytest tests/test_redactor.py -v "$@"

