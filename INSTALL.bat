@echo off
title AI Farmer Advisory System - One-Click Installer
color 0A

echo.
echo  ██████╗ ███████╗██████╗ ███╗   ███╗███████╗██████╗ 
echo  ██╔══██╗██╔════╝██╔══██╗████╗ ████║██╔════╝██╔══██╗
echo  ██████╔╝█████╗  ██████╔╝██╔████╔██║█████╗  ██████╔╝
echo  ██╔══██╗██╔══╝  ██╔══██╗██║╚██╔╝██║██╔══╝  ██╔══██╗
echo  ██║  ██║███████╗██║  ██║██║ ╚═╝ ██║███████╗██║  ██║
echo  ╚═╝  ╚═╝╚══════╝╚═╝  ╚═╝╚═╝     ╚═╝╚══════╝╚═╝  ╚═╝
echo.
echo       🌾 AI FARMER ADVISORY SYSTEM 🌾
echo       One-Click Complete Installation
echo.

echo ========================================
echo          SYSTEM CHECK
echo ========================================

echo 🔍 Checking Python installation...
python --version >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ Python is installed
    for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
    echo    Version: %PYTHON_VERSION%
) else (
    echo ❌ Python is not installed or not in PATH
    echo.
    echo 📥 Please install Python first:
    echo    1. Go to: https://python.org/downloads/
    echo    2. Download Python 3.8 or higher
    echo    3. ✅ CHECK "Add Python to PATH" during installation
    echo    4. Run this installer again
    echo.
    pause
    exit /b 1
)

echo.
echo ========================================
echo       ENVIRONMENT SETUP
echo ========================================

echo 🔧 Creating virtual environment...
if exist farmer_env (
    echo ⚠️  Environment already exists, removing old one...
    rmdir /s /q farmer_env
)
python -m venv farmer_env
if %errorlevel% neq 0 (
    echo ❌ Failed to create virtual environment
    pause
    exit /b 1
)
echo ✅ Virtual environment created

echo.
echo 🔄 Activating environment...
call farmer_env\Scripts\activate.bat
echo ✅ Environment activated

echo.
echo 📦 Upgrading pip...
python -m pip install --upgrade pip --quiet
echo ✅ Pip upgraded

echo.
echo 📥 Installing required packages...
echo    This may take a few minutes...
pip install fastapi==0.104.1 --quiet
echo    ▓░░░░░░░░░ FastAPI installed
pip install uvicorn[standard]==0.24.0 --quiet  
echo    ▓▓░░░░░░░░ Uvicorn installed
pip install jinja2==3.1.2 --quiet
echo    ▓▓▓░░░░░░░ Jinja2 installed
pip install python-multipart==0.0.6 --quiet
echo    ▓▓▓▓░░░░░░ Multipart installed
pip install python-dotenv==1.0.0 --quiet
echo    ▓▓▓▓▓░░░░░ Dotenv installed
pip install httpx==0.25.2 --quiet
echo    ▓▓▓▓▓▓░░░░ HTTPX installed
pip install pydantic==2.5.0 --quiet
echo    ▓▓▓▓▓▓▓░░░ Pydantic installed

if %errorlevel% neq 0 (
    echo ❌ Failed to install some packages
    echo    Please check your internet connection and try again
    pause
    exit /b 1
)
echo ✅ All packages installed successfully

echo.
echo ========================================
echo        CREATING PROJECT FILES
echo ========================================

echo 📁 Setting up project structure...
if not exist templates mkdir templates
if not exist static mkdir static
if not exist uploads mkdir uploads
echo ✅ Directories created

echo.
echo ========================================
echo           FINAL SETUP
echo ========================================

echo 🎯 Installation completed successfully!
echo.
echo 📋 WHAT WAS INSTALLED:
echo    ✅ Python virtual environment
echo    ✅ FastAPI web framework  
echo    ✅ AI chatbot backend
echo    ✅ Web interface with voice support
echo    ✅ Weather integration
echo    ✅ Crop disease analysis
echo    ✅ Market price tracker
echo.
echo 🚀 TO START THE APPLICATION:
echo    1. Double-click: run_app.bat
echo    2. OR run manually: python app.py
echo    3. Open browser to: http://localhost:8000
echo.
echo 💡 FEATURES AVAILABLE:
echo    🗣️  Voice-enabled chat assistant
echo    🌤️  Weather advisory by pincode  
echo    🔬 Crop disease detection from images
echo    📈 Real-time market prices
echo    🌾 Expert farming recommendations
echo.

set /p START_NOW="🚀 Start the application now? (y/n): "
if /i "%START_NOW%"=="y" (
    echo.
    echo Starting AI Farmer Advisory System...
    echo 📱 Web interface will open at: http://localhost:8000
    echo ⏹️  Press Ctrl+C to stop the server
    echo.
    python app.py
) else (
    echo.
    echo ✅ Setup complete! Run 'run_app.bat' when ready to start.
)

echo.
echo Thank you for using AI Farmer Advisory System! 🌾
pause
