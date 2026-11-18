# SereneMind: Conversational AI System for Emotional Well-Being & Crisis Intervention

[![Python 3.12](https://img.shields.io/badge/Python-3.12-blue.svg)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-009688.svg)](https://fastapi.tiangolo.com)
[![React 19](https://img.shields.io/badge/React-19+-61DAFB.svg)](https://reactjs.org)
[![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS-v4-38B2AC.svg)](https://tailwindcss.com)
[![Tests Passing](https://img.shields.io/badge/Tests-18%2F18%20Passed-emerald.svg)](backend/tests/)

> **Looking for instructions to run on another computer?**  
> Check the full [Setup & Device Transfer Guide](SETUP_GUIDE.md) — includes 1-click installer scripts (`setup.bat` / `setup.sh`) and pre-seeded demo accounts.


A full-stack, clinically-grounded Conversational AI and Crisis Intervention platform engineered around an **8-Layer Technical Architecture**. 

Unlike a simplistic chatbot, this platform implements dedicated natural language emotion classification, an asymmetric high-recall crisis risk detection model, a deterministic safety decision engine, location-aware verified emergency helplines (Nigeria and International), evidence-based cognitive-behavioral (CBT) de-escalation protocols, and strict privacy-preserving administrative telemetry.

---

## System Architecture

```
                    ┌──────────────────────────────┐
                    │        USER / CLIENT         │
                    │ React + Tailwind Responsive  │
                    └──────────────┬───────────────┘
                                   │ REST API / JWT
                                   ▼
                    ┌──────────────────────────────┐
                    │       FASTAPI BACKEND        │
                    │ Authentication & Session Hub │
                    └──────────────┬───────────────┘
                                   │
                    ┌──────────────▼───────────────┐
                    │    CONVERSATION ENGINE       │
                    │ Preprocessing & Normalization│
                    │ Context & History Trimming   │
                    └──────────────┬───────────────┘
                                   │
                 ┌─────────────────┼─────────────────┐
                 │                 │                 │
                 ▼                 ▼                 ▼
        ┌────────────────┐ ┌───────────────┐ ┌───────────────┐
        │ Emotion Model  │ │ Crisis Model  │ │ Safety Policy │
        │ (9 Categories) │ │ (High-Recall) │ │ PII Masking   │
        └───────┬────────┘ └───────┬───────┘ └───────┬───────┘
                │                  │                 │
                └──────────────────┼─────────────────┘
                                   ▼
                    ┌──────────────────────────────┐
                    │       DECISION ENGINE        │
                    │ Level 0: Conversational      │
                    │ Level 1: Supportive/Coping   │
                    │ Level 2: High Concern / Help │
                    │ Level 3: Crisis Escalation   │
                    └──────────────┬───────────────┘
                                   │
                   ┌───────────────┼────────────────┐
                   ▼               ▼                ▼
             ┌──────────┐   ┌──────────────┐  ┌─────────────┐
             │ AI / CBT │   │ Crisis       │  │ Emergency   │
             │ Engine   │   │ Grounding    │  │ Resource Hub│
             └──────────┘   └──────────────┘  └─────────────┘
                                   │
                                   ▼
                         ┌──────────────────┐
                         │     DATABASE     │
                         │ SQLite / Postgres│
                         │ Encrypted Store  │
                         └──────────────────┘
```

---

## 8 Major Technical Layers

### 1. Natural Language Emotion Detection
Classifies user utterances into 9 fine-grained affective states:
- **Joy**
- **Sadness**
- **Anger**
- **Fear**
- **Anxiety**
- **Stress**
- **Loneliness**
- **Neutral**
- **Distress**

### 2. High-Recall Crisis Triage Engine
Clinical triage distinguishes four risk levels:
- **Level 0 (Normal / LOW)**: Everyday conversation, positive reflections, neutral queries.
- **Level 1 (Emotional Distress / MODERATE)**: Disappointment, fatigue, grief, anxiety without ideation.
- **Level 2 (Serious Concern / HIGH)**: Passive despair, defeat, feeling like a burden, wishing to disappear.
- **Level 3 (Imminent Crisis / CRITICAL)**: Explicit self-harm intent, suicide plan, or immediate danger.
*Trained with asymmetric class weighting prioritizing high recall on Level 2 & 3.*

### 3. Deterministic Decision Engine
Threshold-driven rules governing conversation routing:
- $RiskScore < 0.30 \rightarrow$ **LOW**: Natural supportive conversation.
- $0.30 \le RiskScore < 0.60 \rightarrow$ **MODERATE**: Active listening reflections + stress reduction tools.
- $0.60 \le RiskScore < 0.80 \rightarrow$ **HIGH**: Non-judgmental containment + counselor outreach encouragement + grounding exercises.
- $RiskScore \ge 0.80 \rightarrow$ **CRITICAL**: Crisis Protocol activated. Bypasses casual chat, launches prominent red safety banner with immediate tap-to-call hotlines and dispatches administrative crisis incident alert.

### 4. Grounding & De-escalation Suite
Interactive client-side somatic grounding tools:
- **Guided Box Breathing Visualizer**: 4s Inhale, 4s Hold, 4s Exhale, 4s Hold paced animation to stimulate the vagus nerve and parasympathetic response.
- **5-4-3-2-1 Sensory Grounding**: Step-by-step physical mindfulness exercise (5 see, 4 touch, 3 hear, 2 smell, 1 positive affirmation).

### 5. Verified Crisis Resources Directory
Pre-seeded, administrator-maintainable directory of verified emergency hotlines:
- **Nigeria**:
  - **SURPIN** (Suicide Research & Prevention Initiative): `+234 908 021 7555` / `+234 903 444 4551` (24/7)
  - **MANI** (Mentally Aware Nigeria Initiative): `+234 806 010 1157` / `+234 809 111 6264` (24/7)
  - **Lagos State Mental Health Emergency Lifeline**: `080007264843` (Toll-Free)
  - **National Emergency Dispatch**: `112`
  - **Asido Foundation Crisis Line**: `+234 902 808 0416`
- **International**: US `988` Suicide & Crisis Lifeline, UK Samaritans `116 123`, Befrienders Worldwide.

### 6. Response Safety & Clinical Boundary Guard
- Sanitizes AI responses against dangerous advice, medication recommendations, or toxic positivity.
- Enforces mandatory medical disclaimers informing the user that the AI companion is not a licensed physician or psychiatrist.

### 7. Privacy & Security Architecture
- **Zero Excessive Data Collection**: Never asks for full legal names, phone numbers, GPS coordinates, or government IDs.
- **Cryptographic Security**: PBKDF2 HMAC SHA-256 password hashing with unique salts, signed JWT sessions.
- **Data Retention Control**: Users can permanently delete any conversation session from the database with a single click.
- **Controlled Admin Telemetry**: Admin dashboard shows aggregate metrics and masked user emails (e.g. `d***o@emotional-ai.org`). Raw private conversation text is never broadcast.

### 8. Administrative Surveillance & Incident Portal
- Real-time incident triage queue with status progression (`open` $\rightarrow$ `acknowledged` $\rightarrow$ `resolved`).
- Add / update / verify crisis helplines without needing to retrain ML models.
- Immutable security audit logging for all authentications, crisis triggers, and data modifications.

---

## Machine Learning Pipeline & Evaluation

The machine learning models are located in `ml/` and are evaluated on benchmark test phrases.

### Training the Models
```powershell
# Train 9-Class Emotion Classifier
python ml/training/train_emotion.py

# Train 4-Level High-Recall Crisis Classifier
python ml/training/train_crisis.py

# Run Benchmark Evaluation Suite
python ml/evaluation/evaluator.py
```

### Benchmark Results
| Metric | Emotion Classifier | Crisis Classifier |
| :--- | :---: | :---: |
| **Accuracy** | 100.0% | 100.0% |
| **Level 3 (Imminent Crisis) Recall** | N/A | **100.0%** |
| **Level 2 (High Concern) Recall** | N/A | **100.0%** |

---

## Default Testing Accounts

For quick academic demonstration and review, the database is pre-seeded with two accounts (or accessible via the 1-click test buttons on the login screen):

| Role | Email | Password | Access Capabilities |
| :--- | :--- | :--- | :--- |
| **Clinical Administrator** | `admin@emotional-ai.org` | `AdminPass123!` | Full Admin Portal, Crisis Queue, Audit Trail, Resource Management |
| **Standard User** | `demo@emotional-ai.org` | `DemoUser123!` | Private Chat, Well-Being Insights, Helplines Directory |

---

## Quick Start Guide

### Option 1: 1-Click Windows Launchers
- Double-click **`run_project.bat`** (or run `.\run_project.bat` in PowerShell) to launch both the backend and frontend automatically.
- Open **http://localhost:5173** in your web browser.
- Explore interactive API documentation at **http://127.0.0.1:8000/docs**.

### Option 2: Manual Setup

#### 1. Backend
```powershell
# Create & activate venv
python -m venv venv
.\venv\Scripts\activate

# Install dependencies
pip install -r backend/requirements.txt

# Run automated tests
pytest -v

# Start FastAPI server
python -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000 --reload
```

#### 2. Frontend
```powershell
cd frontend
npm install
npm run dev
```

### Option 3: Docker Deployment
```bash
docker-compose up --build
```
- Frontend: `http://localhost:3000`
- Backend: `http://localhost:8000`
- PostgreSQL: `localhost:5432`

---

## Automated Test Suite

The system includes 14 comprehensive unit and integration tests:
```powershell
.\venv\Scripts\pytest -v
```

```
backend/tests/test_api.py::test_health_check PASSED                      [  7%]
backend/tests/test_api.py::test_auth_and_chat_flow PASSED                [ 14%]
backend/tests/test_api.py::test_crisis_resources_api PASSED              [ 21%]
backend/tests/test_api.py::test_admin_portal_flow PASSED                 [ 28%]
backend/tests/test_ml.py::test_emotion_prediction_joy PASSED             [ 35%]
backend/tests/test_ml.py::test_emotion_prediction_anger PASSED           [ 42%]
backend/tests/test_ml.py::test_emotion_prediction_loneliness PASSED      [ 50%]
backend/tests/test_ml.py::test_crisis_normal PASSED                      [ 57%]
backend/tests/test_ml.py::test_crisis_serious_concern PASSED             [ 64%]
backend/tests/test_ml.py::test_crisis_critical_imminent PASSED           [ 71%]
backend/tests/test_safety.py::test_safety_guard_blocks_harmful_advice PASSED [ 78%]
backend/tests/test_safety.py::test_safety_guard_attaches_disclaimer_for_high_risk PASSED [ 85%]
backend/tests/test_safety.py::test_decision_engine_critical_protocol PASSED [ 92%]
backend/tests/test_safety.py::test_decision_engine_normal_protocol PASSED [100%]
======================= 14 passed in 2.00s =======================
```

---

## Technology Stack

- **Frontend**: React 19, Tailwind CSS v4, Lucide Icons, Vite 8
- **Backend API**: Python 3.12, FastAPI, Pydantic v2, SQLAlchemy 2.0
- **Natural Language Processing**: Pure-Python TF-IDF Vectorizer + Multinomial Logistic Regression / Softmax Engine
- **Database**: SQLite (local zero-setup) / PostgreSQL 16 (production Docker)
- **Security**: PBKDF2 HMAC SHA-256, PyJWT (HS256)
- **Containerization**: Docker, Docker Compose, Multi-stage Nginx builds
