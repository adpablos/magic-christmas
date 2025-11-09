#!/bin/bash

# Test runner script for MagicMessage backend

echo "🎄 MagicMessage Test Suite 🎄"
echo ""

# Check if virtual environment is activated
if [ -z "$VIRTUAL_ENV" ]; then
    echo "⚠️  Warning: No virtual environment detected"
    echo "   Run: source venv/bin/activate"
    echo ""
fi

# Install test dependencies if needed
echo "📦 Installing test dependencies..."
pip install -q -r requirements.txt
pip install -q -r requirements-dev.txt

echo ""
echo "🧪 Running tests..."
pytest tests/ -v --cov=app --cov-report=term-missing --cov-report=html

echo ""
echo "📊 Test coverage report generated in htmlcov/index.html"
