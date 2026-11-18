#!/bin/bash
# SereneMind: Emotional Well-Being & Crisis Intervention AI Launcher

DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$DIR"

echo "================================================================"
echo " Starting SereneMind Backend (FastAPI on http://127.0.0.1:8008) "
echo "================================================================"

PYTHONPATH="backend:." ./venv/bin/python -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8008 --reload &
BACKEND_PID=$!

echo "[*] Waiting 3 seconds for backend initialization..."
sleep 3

echo "================================================================"
echo " Starting SereneMind Frontend (React on http://localhost:5173)   "
echo "================================================================"

cd frontend
npm run dev &
FRONTEND_PID=$!
cd ..

trap "kill $BACKEND_PID $FRONTEND_PID; exit" INT TERM EXIT

echo ""
echo "[✓] Both services are running!"
echo "Backend Docs: http://127.0.0.1:8008/docs"
echo "Frontend App: http://localhost:5173"
echo "Press Ctrl+C to stop both servers."

wait
