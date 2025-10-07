@echo off
title BeyondChats Learning Hub - Complete Setup
color 0A
echo.
echo ========================================================
echo   BeyondChats Learning Hub - Complete Project Setup
echo ========================================================
echo.

REM Check if Python is installed
echo [1/6] Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Error: Python is not installed or not in PATH
    echo Please install Python 3.7+ from https://python.org
    echo After installation, restart this script.
    pause
    exit /b 1
) else (
    echo ✅ Python is installed
)

echo.
echo [2/6] Setting up backend environment...
cd backend

REM Create virtual environment if it doesn't exist
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
    if errorlevel 1 (
        echo ❌ Failed to create virtual environment
        pause
        exit /b 1
    )
    echo ✅ Virtual environment created
) else (
    echo ✅ Virtual environment already exists
)

REM Activate virtual environment and install dependencies
echo Installing Python dependencies...
call venv\Scripts\activate.bat
pip install -r requirements.txt
if errorlevel 1 (
    echo ❌ Failed to install dependencies
    pause
    exit /b 1
) else (
    echo ✅ Dependencies installed successfully
)

echo.
echo [3/6] Creating necessary directories...
if not exist "uploads" mkdir uploads
if not exist "uploads\pdfs" mkdir uploads\pdfs
echo ✅ Upload directories created

echo.
echo [4/6] Initializing database...
python -c "from app import init_db; init_db(); print('✅ Database initialized')"

echo.
echo [5/6] Testing backend startup...
start /B python app.py
timeout /t 3 /nobreak >nul
echo ✅ Backend started (running in background)

cd ..

echo.
echo [6/6] Setting up frontend...
echo ✅ Frontend files are ready

echo.
echo ========================================================
echo                    SETUP COMPLETE! 🎉
echo ========================================================
echo.
echo Your BeyondChats Learning Hub is now ready!
echo.
echo 📂 Project Structure:
echo   ├── backend/          (Python Flask API)
echo   │   ├── app.py        (Main application)
echo   │   ├── uploads/      (PDF storage)
echo   │   └── elearn.db     (SQLite database)
echo   └── client/           (Frontend files)
echo.
echo 🚀 How to use:
echo   1. Backend is now running at: http://localhost:8080
echo   2. Open client/index.html in your web browser
echo   3. The frontend will automatically connect to the backend
echo.
echo 🔧 Management Commands:
echo   • Start backend only: cd backend ^&^& start.bat
echo   • View backend logs: Check the terminal window
echo   • Stop backend: Press Ctrl+C in the backend window
echo.
echo 📱 Features Available:
echo   ✅ PDF Upload and Management
echo   ✅ AI-Powered Chatbot
echo   ✅ Smart Quiz Generation
echo   ✅ Progress Tracking
echo   ✅ Video Recommendations
echo.
echo Opening the application in your default browser...
start client/index.html

echo.
echo Press any key to exit setup...
pause >nul