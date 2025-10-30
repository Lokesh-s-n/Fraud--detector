#!/bin/bash

# Fraud Detection ML Service Runner Script

set -e

echo "🚀 Starting Fraud Detection ML Service..."

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

# Check if pip is installed
if ! command -v pip3 &> /dev/null; then
    echo "❌ pip3 is not installed. Please install pip3."
    exit 1
fi

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "📥 Installing dependencies..."
pip install -r requirements.txt

# Create necessary directories
echo "📁 Creating directories..."
mkdir -p models logs

# Check if Redis is running
echo "🔍 Checking Redis connection..."
if ! redis-cli ping &> /dev/null; then
    echo "⚠️  Redis is not running. Please start Redis server:"
    echo "   redis-server"
    echo ""
    echo "Or use Docker:"
    echo "   docker run -d -p 6379:6379 redis:7-alpine"
    exit 1
fi

# Check if MongoDB is running
echo "🔍 Checking MongoDB connection..."
if ! mongosh --eval "db.adminCommand('ping')" &> /dev/null; then
    echo "⚠️  MongoDB is not running. Please start MongoDB server:"
    echo "   mongod"
    echo ""
    echo "Or use Docker:"
    echo "   docker run -d -p 27017:27017 mongo:7"
    exit 1
fi

# Start the service
echo "🎯 Starting fraud detection service..."
python app.py
