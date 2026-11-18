@echo off
setlocal enabledelayedexpansion
title SereneMind AI - Automated Setup
echo ================================================================
echo  SereneMind: Emotional Well-Being & Crisis Intervention AI
echo  Automated Environment Setup & Demo Data Initializer
echo ================================================================
echo.

cd /d "%~dp0"

:: 1. Check Python
echo [*] Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed or not in PATH!
    echo Please install Python 3.10, 3.11, or 3.12 from https://www.python.org/
    echo Make sure to check "Add Python to PATH" during installation.
    pause
    exit /b 1
)
python --version

:: 2. Check Node.js
echo.
echo [*] Checking Node.js installation...
node --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Node.js is not installed or not in PATH!
    echo Please install Node.js (v18+) from https://nodejs.org/
    pause
    exit /b 1
)
node --version

:: 3. Python Virtual Environment Setup
echo.
echo [*] Setting up Python virtual environment...
if not exist "venv" (
    echo [*] Creating virtual environment in .\venv ...
    python -m venv venv
    if errorlevel 1 (
        echo [ERROR] Failed to create virtual environment.
        pause
        exit /b 1
    )
) else (
    echo [✓] Virtual environment already exists.
)

:: 4. Install Backend Dependencies
echo.
echo [*] Installing backend Python dependencies...
"%~dp0venv\Scripts\python.exe" -m pip install --upgrade pip
"%~dp0venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 (
    echo [ERROR] Failed to install backend dependencies.
    pause
    exit /b 1
)

:: 5. Environment Configuration Setup
echo.
echo [*] Checking environment configuration (.env)...
if not exist ".env" (
    echo [*] Copying .env.example to .env ...
    copy ".env.example" ".env" >nul
    echo [✓] Created .env file. You can add your Google Gemini API key if desired.
) else (
    echo [✓] .env file already exists.
)

:: 6. Seed Demo Data & Build Database
echo.
echo [*] Initializing database & populating verified demo data...
set PYTHONPATH=%~dp0backend;%~dp0
"%~dp0venv\Scripts\python.exe" backend\seed_demo_data.py
if errorlevel 1 (
    echo [ERROR] Failed to seed demo data.
    pause
    exit /b 1
)

:: 7. Install Frontend Dependencies
echo.
echo [*] Installing frontend Node modules...
cd frontend
call npm install
if errorlevel 1 (
    echo [ERROR] Failed to install frontend dependencies.
    pause
    exit /b 1
)
cd ..

echo.
echo ================================================================
echo  [✓] SETUP COMPLETED SUCCESSFULLY!
echo ================================================================
echo.
echo  Default Accounts Created:
echo    - Demo User:     demo@emotional-ai.org  / DemoUser123!
echo    - Administrator: admin@emotional-ai.org / AdminPass123!
echo    - Student User:  student@emotional-ai.org / StudentPass123!
echo.
echo  To launch the system at any time, run:
echo    ^> run_project.bat
echo.
echo  Access Points:
echo    - Web Application: http://localhost:5173
echo    - Backend API:     http://127.0.0.1:8008 (Swagger: /docs)
echo ================================================================
echo.
pause
