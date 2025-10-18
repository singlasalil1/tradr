#!/bin/bash

# Redis Setup Script for Stock Discovery Service

echo "🚀 Setting up Redis cache for Stock Discovery Service"

# Check if Redis is installed
if ! command -v redis-server &> /dev/null; then
    echo "❌ Redis is not installed."
    echo "Please install Redis:"
    echo "  macOS: brew install redis"
    echo "  Ubuntu: sudo apt install redis-server"
    echo "  CentOS: sudo yum install redis"
    exit 1
fi

echo "✅ Redis found"

# Check if Redis is running
if ! redis-cli ping &> /dev/null; then
    echo "📡 Starting Redis server..."

    # Try to start Redis with custom config
    if [ -f "redis.conf" ]; then
        echo "Using custom Redis configuration"
        redis-server redis.conf &
    else
        echo "Using default Redis configuration"
        redis-server &
    fi

    # Wait for Redis to start
    sleep 2

    if redis-cli ping &> /dev/null; then
        echo "✅ Redis started successfully"
    else
        echo "❌ Failed to start Redis"
        exit 1
    fi
else
    echo "✅ Redis is already running"
fi

# Test Redis connection
echo "🧪 Testing Redis connection..."
redis-cli ping
if [ $? -eq 0 ]; then
    echo "✅ Redis connection test passed"
else
    echo "❌ Redis connection test failed"
    exit 1
fi

# Set up environment file if it doesn't exist
if [ ! -f ".env" ]; then
    echo "📝 Creating .env file from template..."
    cp .env.example .env
    echo "✅ Created .env file - please review and modify if needed"
fi

# Install Python requirements
echo "📦 Installing Python requirements..."
pip install -r requirements.txt

echo ""
echo "🎉 Redis cache setup complete!"
echo ""
echo "📋 Next steps:"
echo "  1. Review .env file and adjust Redis settings if needed"
echo "  2. Start the API server: python api_server.py"
echo "  3. Test the cache: curl http://localhost:8002/cache/stats"
echo ""
echo "🔧 Redis management commands:"
echo "  - Check status: redis-cli ping"
echo "  - Monitor: redis-cli monitor"
echo "  - Clear all data: redis-cli flushall"
echo "  - Stop Redis: redis-cli shutdown"