#!/bin/bash
# Start Options Strategy Service

echo "🚀 Starting Options Strategy Service..."

# Check if requirements are installed
if ! python3 -c "import flask" 2>/dev/null; then
    echo "📦 Installing dependencies..."
    pip3 install -r requirements.txt
fi

# Create strategies directory if it doesn't exist
mkdir -p strategies/options

# Start the service
echo "🔧 Starting API server on http://localhost:5002"
python3 api_server.py
