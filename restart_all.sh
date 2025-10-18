#!/bin/bash
# Script to cleanly stop all services and restart

echo "🛑 Stopping all running services..."

# Kill all Python processes related to services
pkill -f "services/.*app.py"
pkill -f "services/ai-analysis-service/start_api.py"
pkill -f "services/strategy-service/api_server.py"
pkill -f "services/web-ui/start_ui.py"

# Kill node processes on port 3000
lsof -ti:3000 | xargs kill -9 2>/dev/null

# Wait a moment for cleanup
sleep 2

echo "✅ All services stopped"
echo "🚀 Starting all services..."

# Start microservices
python3 start_microservices.py
