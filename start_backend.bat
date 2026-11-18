@echo off
title Emotional AI - Backend Server
echo =======================================================
echo Starting Emotional AI & Crisis Intervention Backend...
echo =======================================================
cd /d %~dp0
set PYTHONPATH=%~dp0backend;%~dp0

if exist "%~dp0venv\Scripts\python.exe" (
    "%~dp0venv\Scripts\python.exe" -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8008 --reload
) else (
    python -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8008 --reload
)

pause
