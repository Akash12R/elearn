@echo off
echo Starting BeyondChats Learning Hub Backend...
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python is not installed or not in PATH
    echo Please install Python 3.7+ from https://python.org
    pause
    exit /b 1
)

REM Create virtual environment if it doesn't exist
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Install requirements if needed
echo Installing/updating dependencies...
pip install -r requirements.txt

REM Create upload directory if it doesn't exist
if not exist "uploads\pdfs" (
    echo Creating upload directory...
    mkdir uploads\pdfs
)

echo.
echo Starting Flask application...
echo Backend will be available at: http://localhost:8080
echo Press Ctrl+C to stop the server
echo.

python app.py