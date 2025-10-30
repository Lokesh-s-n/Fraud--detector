#!/bin/bash

# WSL Runner Script for Fraud Detection ML Service

set -e

echo "🚀 Starting Fraud Detection ML Service in WSL..."

# Check if we're in WSL
if ! grep -q Microsoft /proc/version; then
    echo "⚠️  This script is designed for WSL. You may encounter issues on native Linux."
fi

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please run setup-wsl.sh first."
    exit 1
fi

# Check if pip is installed
if ! command -v pip3 &> /dev/null; then
    echo "❌ pip3 is not installed. Please run setup-wsl.sh first."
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

# Install dependencies if not already installed
if [ ! -f "venv/pyvenv.cfg" ] || ! pip list | grep -q "scikit-learn"; then
    echo "📥 Installing dependencies..."
    pip install -r requirements.txt
fi

# Create necessary directories
echo "📁 Creating directories..."
mkdir -p models logs

# Check if Redis is running
echo "🔍 Checking Redis connection..."
if ! redis-cli ping &> /dev/null; then
    echo "⚠️  Redis is not running. Starting Redis..."
    sudo systemctl start redis-server
    sleep 2
    
    if ! redis-cli ping &> /dev/null; then
        echo "❌ Failed to start Redis. Please check Redis installation."
        exit 1
    fi
fi

# Check if MongoDB is running
echo "🔍 Checking MongoDB connection..."
if ! mongosh --eval "db.adminCommand('ping')" &> /dev/null; then
    echo "⚠️  MongoDB is not running. Starting MongoDB..."
    sudo systemctl start mongodb
    sleep 2
    
    if ! mongosh --eval "db.adminCommand('ping')" &> /dev/null; then
        echo "❌ Failed to start MongoDB. Please check MongoDB installation."
        exit 1
    fi
fi

echo "✅ All services are running!"
echo "🎯 Starting fraud detection service..."

# Start the service
python app.py
