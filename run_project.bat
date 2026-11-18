@echo off
title SereneMind AI Launcher
echo ================================================================
echo  SereneMind: Emotional Well-Being & Crisis Intervention AI
echo ================================================================
echo Launching FastAPI Backend on http://127.0.0.1:8008 ...
start "SereneMind Backend" cmd /k "%~dp0start_backend.bat"

timeout /t 3 /nobreak > nul

echo Launching React Frontend on http://localhost:5173 ...
start "SereneMind Frontend" cmd /k "%~dp0start_frontend.bat"

echo.
echo [✓] Both services launched successfully!
echo Backend Swagger API: http://127.0.0.1:8008/docs
echo Frontend Web App:   http://localhost:5173
echo.
pause
