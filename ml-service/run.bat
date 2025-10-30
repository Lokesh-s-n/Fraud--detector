@echo off
REM Fraud Detection ML Service Runner Script for Windows

echo 🚀 Starting Fraud Detection ML Service...

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python is not installed. Please install Python 3.8 or higher.
    pause
    exit /b 1
)

REM Check if pip is installed
pip --version >nul 2>&1
if errorlevel 1 (
    echo ❌ pip is not installed. Please install pip.
    pause
    exit /b 1
)

REM Create virtual environment if it doesn't exist
if not exist "venv" (
    echo 📦 Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
echo 🔧 Activating virtual environment...
call venv\Scripts\activate.bat

REM Install dependencies
echo 📥 Installing dependencies...
pip install -r requirements.txt

REM Create necessary directories
echo 📁 Creating directories...
if not exist "models" mkdir models
if not exist "logs" mkdir logs

REM Check if Redis is running (optional check)
echo 🔍 Checking Redis connection...
redis-cli ping >nul 2>&1
if errorlevel 1 (
    echo ⚠️  Redis connection failed. Please ensure Redis is running:
    echo    redis-server
    echo    Or use Docker: docker run -d -p 6379:6379 redis:7-alpine
    echo.
    echo Press any key to continue anyway...
    pause >nul
)

REM Check if MongoDB is running (optional check)
echo 🔍 Checking MongoDB connection...
mongosh --eval "db.adminCommand('ping')" >nul 2>&1
if errorlevel 1 (
    echo ⚠️  MongoDB connection failed. Please ensure MongoDB is running:
    echo    mongod
    echo    Or use Docker: docker run -d -p 27017:27017 mongo:7
    echo.
    echo Press any key to continue anyway...
    pause >nul
)

REM Start the service
echo 🎯 Starting fraud detection service...
python app.py

pause

