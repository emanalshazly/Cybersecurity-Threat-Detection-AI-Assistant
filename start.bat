@echo off
REM Startup script for Cybersecurity Threat Detection AI Assistant (Windows)

echo ============================================
echo   Cybersecurity Threat Detection AI Assistant
echo ============================================
echo.

REM Check if .env file exists
if not exist .env (
    echo WARNING: .env file not found!
    echo Creating .env from .env.example...
    copy .env.example .env
    echo .env file created. Please edit it with your API keys before running.
    echo.
    pause
    exit /b 1
)

REM Check if virtual environment exists
if not exist venv (
    echo Creating virtual environment...
    python -m venv venv
    echo Virtual environment created
    echo.
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Check if dependencies are installed
python -c "import flask" 2>nul
if errorlevel 1 (
    echo Installing dependencies...
    pip install -r requirements.txt
    echo Dependencies installed
    echo.
)

REM Create logs directory if it doesn't exist
if not exist logs mkdir logs

echo Starting Unified API on port 5000...
echo Dashboard will be available at: http://localhost:5000
echo.
echo Press Ctrl+C to stop the server
echo.

REM Start the application
python app.py
