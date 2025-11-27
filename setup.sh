#!/bin/bash
# Setup script for local development

echo "Setting up Vector Database API..."

# Create virtual environment
if [ ! -d "venv" ]; then
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env if it doesn't exist
if [ ! -f ".env" ]; then
    cp .env.example .env
fi

echo "Setup complete!"
echo ""
echo "To activate: source venv/bin/activate"
echo "To start API: uvicorn app.main:app --reload"
echo "To run tests: pytest"
