#!/bin/bash
# SereneMind: Emotional Well-Being & Crisis Intervention AI
# Automated Setup Script for Linux / macOS

set -e

DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$DIR"

echo "================================================================"
echo " SereneMind: Emotional Well-Being & Crisis Intervention AI"
echo " Automated Setup & Demo Data Initializer (Linux / macOS)"
echo "================================================================"

# 1. Check Python
if ! command -v python3 &> /dev/null; then
    echo "[ERROR] python3 could not be found. Please install Python 3.10+."
    exit 1
fi
echo "[*] Using $(python3 --version)"

# 2. Check Node
if ! command -v node &> /dev/null; then
    echo "[ERROR] Node.js could not be found. Please install Node.js 18+."
    exit 1
fi
echo "[*] Using Node $(node --version)"

# 3. Create venv
if [ ! -d "venv" ]; then
    echo "[*] Creating Python virtual environment in ./venv ..."
    python3 -m venv venv
else
    echo "[✓] Virtual environment already exists."
fi

# 4. Install backend dependencies
echo "[*] Installing backend dependencies..."
./venv/bin/pip install --upgrade pip
./venv/bin/pip install -r requirements.txt

# 5. Environment config
if [ ! -f ".env" ]; then
    echo "[*] Creating .env from .env.example ..."
    cp .env.example .env
fi

# 6. Seed demo database
echo "[*] Initializing database & populating demo data..."
PYTHONPATH="backend:." ./venv/bin/python backend/seed_demo_data.py

# 7. Frontend dependencies
echo "[*] Installing frontend dependencies..."
cd frontend
npm install
cd ..

echo "================================================================"
echo "[✓] Setup completed successfully!"
echo "Default Accounts:"
echo "  Demo User:     demo@emotional-ai.org  / DemoUser123!"
echo "  Administrator: admin@emotional-ai.org / AdminPass123!"
echo "  Student User:  student@emotional-ai.org / StudentPass123!"
echo ""
echo "To start the system, run:"
echo "  ./run_project.sh"
echo "================================================================"
