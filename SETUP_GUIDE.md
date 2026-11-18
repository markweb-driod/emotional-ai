# SereneMind: Setup & Transfer Guide

This guide provides step-by-step instructions for transferring, installing, and running **SereneMind (Conversational AI System for Emotional Well-Being & Crisis Intervention)** on another machine (Windows, macOS, or Linux).

---

## Table of Contents
1. [Prerequisites](#prerequisites)
2. [What to Copy to the New Device](#what-to-copy-to-the-new-device)
3. [Windows: 1-Click Automated Setup](#windows-1-click-automated-setup-recommended)
4. [macOS / Linux: Automated Setup](#macos--linux-automated-setup)
5. [Manual Step-by-Step Setup](#manual-step-by-step-setup)
6. [Pre-Seeded Demo Accounts & Data](#pre-seeded-demo-accounts--data)
7. [AI Engine & Google Gemini Setup](#ai-engine--google-gemini-setup)
8. [System Architecture & Port Reference](#system-architecture--port-reference)
9. [Troubleshooting & FAQs](#troubleshooting--faqs)

---

## 1. Prerequisites

Before starting, ensure the new device has the following installed:

| Tool | Recommended Version | Download Link | Notes |
|---|---|---|---|
| **Python** | **3.10, 3.11, or 3.12** | [python.org](https://www.python.org/downloads/) | **IMPORTANT:** Check *"Add Python to PATH"* during Windows installation. |
| **Node.js** | **v18, v20, or v22 (LTS)** | [nodejs.org](https://nodejs.org/) | Includes `npm` package manager. |
| **Git** (optional) | Latest | [git-scm.com](https://git-scm.com/) | If cloning via repository. |

---

## 2. What to Copy to the New Device

If copying via **USB drive, zip archive, or direct folder transfer**, copy the entire `O2` project folder.

### Folders & Files That MUST Be Included:
- `backend/` (FastAPI backend code, models, tests)
- `frontend/` (React Vite client, source code, config)
- `ml/` (Datasets, preprocessing, training pipelines, trained models)
- `requirements.txt` & `backend/requirements.txt` (Python dependencies)
- `.env.example` (Environment template)
- `setup.bat` / `run_project.bat` / `start_backend.bat` / `start_frontend.bat` (Windows launchers)
- `setup.sh` / `run_project.sh` (macOS / Linux launchers)
- `emotional_ai.db` (The SQLite database containing pre-seeded demo data)

### Folders You Can Safely Omit (To Save Transfer Size):
- `venv/` (Will be automatically rebuilt on the new machine)
- `frontend/node_modules/` (Will be reinstalled via `npm install`)
- `frontend/dist/` (Build artifact; re-created via `npm run build`)
- `.pytest_cache/` & `__pycache__/`

> **Note on Database Transfer:** If you copy `emotional_ai.db`, all existing conversations and metrics are transferred as-is. If you do not copy `emotional_ai.db`, the automated setup script will automatically recreate the database schema and populate it with rich academic demo data.

---

## 3. Windows: 1-Click Automated Setup (Recommended)

1. Open the transferred project folder (`O2`).
2. Double-click **`setup.bat`**.
   - It verifies Python and Node.js.
   - It creates the Python virtual environment (`venv`).
   - It installs all backend packages (`pip install -r requirements.txt`).
   - It copies `.env.example` to `.env` if `.env` is missing.
   - It verifies or seeds the SQLite database (`emotional_ai.db`) with full demo data.
   - It installs frontend dependencies (`npm install`).
3. Once `setup.bat` finishes, double-click **`run_project.bat`**.
   - Two terminal windows will open: one for the **FastAPI Backend (port 8008)** and one for the **React Frontend (port 5173)**.
4. Open your browser and navigate to:
   ```
   http://localhost:5173
   ```

---

## 4. macOS / Linux: Automated Setup

1. Open a terminal in the project directory:
   ```bash
   cd /path/to/O2
   ```
2. Make scripts executable:
   ```bash
   chmod +x setup.sh run_project.sh
   ```
3. Run the automated installer:
   ```bash
   ./setup.sh
   ```
4. Start both servers:
   ```bash
   ./run_project.sh
   ```
5. Open your browser to `http://localhost:5173`.

---

## 5. Manual Step-by-Step Setup

If you prefer running commands manually in your terminal, follow these steps:

### Step 5.1: Backend Virtual Environment & Dependencies
```powershell
# Open terminal in project root (c:\...\O2)
python -m venv venv

# Activate virtual environment
# Windows PowerShell:
.\venv\Scripts\Activate.ps1
# Windows Command Prompt:
.\venv\Scripts\activate.bat
# macOS / Linux:
source venv/bin/activate

# Upgrade pip & install dependencies
pip install --upgrade pip
pip install -r requirements.txt
```

### Step 5.2: Environment File Setup
```powershell
# Copy environment configuration
copy .env.example .env    # Windows
cp .env.example .env      # macOS / Linux
```

### Step 5.3: Seed Demo Data
Ensure the database and demo analytics are populated:
```powershell
# Set PYTHONPATH and execute seeder
$env:PYTHONPATH="backend;."                           # Windows PowerShell
set PYTHONPATH=backend;.                              # Windows CMD
export PYTHONPATH="backend:."                         # macOS / Linux

python backend/seed_demo_data.py
```
*(If you ever want to reset the database back to clean demo data, run: `python backend/seed_demo_data.py --reset`)*

### Step 5.4: Frontend Installation
```powershell
cd frontend
npm install
cd ..
```

### Step 5.5: Launch Servers
In **Terminal 1** (Backend):
```powershell
$env:PYTHONPATH="backend;."
.\venv\Scripts\python -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8008 --reload
```
In **Terminal 2** (Frontend):
```powershell
cd frontend
npm run dev
```

---

## 6. Pre-Seeded Demo Accounts & Data

The system includes pre-configured accounts and realistic data so you can demonstrate all features immediately:

### Login Accounts

| Role | Email | Password | Access & Features |
|---|---|---|---|
| **Demo User** | `demo@emotional-ai.org` | `DemoUser123!` | Standard user chat, personal insights, mood trajectory, grounding tools. |
| **Student Demo** | `student@emotional-ai.org` | `StudentPass123!` | Student account with open crisis escalation incident. |
| **Administrator** | `admin@emotional-ai.org` | `AdminPass123!` | Admin Portal: Crisis escalation queue, system triage metrics, resource directory editor, live AI model credentials, security audit logs. |

### Pre-Seeded Demo Content in the Database:
1. **Clinical Chat History (Demo User)**:
   - *Session 1: "Academic Stress & Exam Pressure"* (Demonstrates low-risk distress, Catastrophizing distortion detection, Box Breathing prescription, and progress celebration).
   - *Session 2: "Navigating Isolation & Low Energy"* (Demonstrates moderate risk, Overgeneralization reframing, and 5-4-3-2-1 Sensory Grounding).
   - *Session 3: "Acute Distress & Safety Protocol"* (Demonstrates high-risk escalation, automatic trigger detection, emergency hotline insertion, and confirmed de-escalation).
2. **Crisis Escalation Surveillance Queue (Admin Portal)**:
   - **Open Incident**: High-risk trigger from student account requiring review.
   - **Acknowledged Incident**: High-risk trigger under review with clinical notes.
   - **Resolved Incident**: Critical distress incident marked resolved with emergency hotline contact confirmed.
3. **Verified Crisis Directory**:
   - 8 pre-seeded, verified 24/7 helplines (SURPIN Nigeria, MANI, Lagos Lifeline, 112, 988 US, Samaritans UK, Befrienders Global).
4. **Security Audit Trail**:
   - Logged administrative logins, resource edits, and AI engine credential updates.

---

## 7. AI Engine & Google Gemini Setup

The platform uses a hybrid AI architecture:

1. **Zero-Token Offline Mode (Default Fallback)**:
   - The built-in **Autonomous ReAct Clinical Agent** requires no external API keys and has zero external dependencies. It conducts clinical deliberations, detects cognitive distortions, and selects grounding tools offline.
2. **Google Gemini (Primary External Brain)**:
   - To connect Google Gemini, open `.env` and paste your free key from [Google AI Studio](https://aistudio.google.com/app/apikey):
     ```env
     PRIMARY_LLM_PROVIDER=gemini
     GEMINI_API_KEY=AIzaSyYourActualKeyHere
     GEMINI_MODEL=gemini-flash-lite-latest
     ```
   - *Alternative:* You can also paste your Gemini API key in the web UI by logging into the **Admin Portal** (`admin@emotional-ai.org`) $\rightarrow$ **"AI Agent Engine & LLMs"** tab $\rightarrow$ click **Save & Activate**.

---

## 8. System Architecture & Port Reference

```
  ┌───────────────────────────────┐
  │  React Client (Vite Dev)      │
  │  http://localhost:5173        │
  └──────────────┬────────────────┘
                 │ /api/* reverse-proxy
                 ▼
  ┌───────────────────────────────┐
  │  FastAPI Backend Server       │
  │  http://127.0.0.1:8008        │
  │  (Interactive Swagger: /docs) │
  └──────────────┬────────────────┘
                 │
        ┌────────┴────────┐
        ▼                 ▼
 ┌──────────────┐  ┌──────────────┐
 │ ML Models    │  │ SQLite DB    │
 │ (.pkl files) │  │ (.db file)   │
 └──────────────┘  └──────────────┘
```

- **Port 5173**: React Frontend Web UI.
- **Port 8008**: FastAPI Backend REST API.
  *(Port `8008` is selected specifically so the application never conflicts with local Apache, XAMPP, or PHP servers running on ports 80, 8000, or 8001).*

---

## 9. Troubleshooting & FAQs

### Q1: `setup.bat` says "Python is not recognized"
- **Solution:** Re-run the Python installer, choose "Modify", and make sure **"Add Python to PATH"** is checked. Alternatively, add `C:\Users\<YourUser>\AppData\Local\Programs\Python\Python312` to your Windows Environment Variables.

### Q2: PowerShell says "Execution of scripts is disabled on this system"
- **Solution:** Run the following command in PowerShell to permit virtual environment activation:
  ```powershell
  Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
  ```

### Q3: How do I verify all automated tests are passing?
- Run the test suite using `pytest`:
  ```powershell
  .\venv\Scripts\pytest -v
  ```
  All 18 unit, integration, ML, and safety tests should pass.

### Q4: How do I reset the database to a clean slate with fresh demo data?
- Execute the seeder with `--reset`:
  ```powershell
  .\venv\Scripts\python backend/seed_demo_data.py --reset
  ```

### Q5: Can I transfer this onto a USB drive?
- **Yes.** Copy the entire folder. On the new computer, open the folder and run `setup.bat` (Windows) or `./setup.sh` (Mac/Linux). Everything will be configured automatically.
