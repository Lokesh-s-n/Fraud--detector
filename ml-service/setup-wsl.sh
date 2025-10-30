#!/bin/bash

# WSL Setup Script for Fraud Detection ML Microservice
# This script sets up the complete environment in WSL

set -e

echo "🚀 Setting up Fraud Detection ML Microservice in WSL..."

# Update system packages
echo "📦 Updating system packages..."
sudo apt update && sudo apt upgrade -y

# Install required system packages
echo "🔧 Installing system dependencies..."
sudo apt install -y \
    python3 \
    python3-pip \
    python3-venv \
    redis-server \
    mongodb \
    curl \
    wget \
    git \
    build-essential

# Start Redis service
echo "🔴 Starting Redis service..."
sudo systemctl start redis-server
sudo systemctl enable redis-server

# Start MongoDB service
echo "🍃 Starting MongoDB service..."
sudo systemctl start mongodb
sudo systemctl enable mongodb

# Verify services are running
echo "🔍 Verifying services..."
if redis-cli ping | grep -q "PONG"; then
    echo "✅ Redis is running"
else
    echo "❌ Redis failed to start"
    exit 1
fi

if mongosh --eval "db.adminCommand('ping')" | grep -q "ok"; then
    echo "✅ MongoDB is running"
else
    echo "❌ MongoDB failed to start"
    exit 1
fi

# Create Python virtual environment
echo "🐍 Setting up Python environment..."
python3 -m venv venv
source venv/bin/activate

# Upgrade pip
pip install --upgrade pip

# Install Python dependencies
echo "📥 Installing Python dependencies..."
pip install -r requirements.txt

# Create necessary directories
echo "📁 Creating directories..."
mkdir -p models logs

# Set permissions
chmod +x run.sh
chmod +x test_data_generator.py

echo "✅ WSL setup completed successfully!"
echo ""
echo "🎯 To start the service:"
echo "   source venv/bin/activate"
echo "   python app.py"
echo ""
echo "🧪 To generate test data:"
echo "   python test_data_generator.py --count 10"
echo ""
echo "📊 To check services:"
echo "   redis-cli ping"
echo "   mongosh --eval \"db.adminCommand('ping')\""
