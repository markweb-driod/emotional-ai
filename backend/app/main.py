"""FastAPI Application Entry Point.
Sets up middlewares, CORS, database lifecycle, and API routing.
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path

from app.core.config import settings
from app.db.base import Base
from app.db.session import engine, SessionLocal
from app.db.seed_data import seed_database
from app.ml.classifier_service import ml_service
from app.api import auth, chat, resources, admin


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Initialize tables and seed data
    print("[*] Initializing database schema...")
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    try:
        seed_database(db)
    finally:
        db.close()
        
    # Ensure models are loaded
    ml_service._load_models()
    print("[*] Emotional AI & Crisis Intervention System initialized successfully.")
    yield
    # Shutdown
    print("[*] Shutting down application...")


app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description=(
        "Conversational AI System for Emotional Well-Being and Crisis Intervention. "
        "Engineered with 8-layer architecture featuring ML emotion detection, "
        "high-recall crisis triage, decision engine, safety policy enforcement, "
        "and privacy-preserving administrative controls."
    ),
    lifespan=lifespan
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register API Routers
app.include_router(auth.router, prefix=settings.API_V1_STR)
app.include_router(chat.router, prefix=settings.API_V1_STR)
app.include_router(resources.router, prefix=settings.API_V1_STR)
app.include_router(admin.router, prefix=settings.API_V1_STR)


@app.get("/api/health")
def health_check():
    """System health check and operational status."""
    return {
        "status": "healthy",
        "service": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "emotion_model_loaded": ml_service.emotion_model is not None,
        "crisis_model_loaded": ml_service.crisis_model is not None
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
