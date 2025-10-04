#!/bin/bash
# Run file redaction tests

echo "🔧 Activating virtual environment..."
source .venv/bin/activate

echo "🧪 Running file redaction tests..."
python test_file_redaction.py

echo ""
echo "✨ Test complete!"
