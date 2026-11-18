import os
from pathlib import Path
from typing import List
from dotenv import load_dotenv

# Root project directory
BASE_DIR = Path(__file__).resolve().parent.parent.parent.parent

# Load environment variables from .env file (checked at root and backend directory)
load_dotenv(BASE_DIR / ".env", override=False)
load_dotenv(BASE_DIR / "backend" / ".env", override=False)


class Settings:
    BASE_DIR: Path = BASE_DIR
    PROJECT_NAME: str = "Emotional Well-Being & Crisis Intervention AI"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api"
    
    # Security
    SECRET_KEY: str = os.getenv("SECRET_KEY", "super-secret-emotional-ai-key-change-in-production-2026")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 days
    
    # Database
    # Default to local SQLite for instant zero-dependency execution, overrideable with Postgres URI
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        f"sqlite:///{BASE_DIR}/emotional_ai.db"
    )
    
    # CORS
    CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://localhost:5173",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:5173",
        "*"
    ]
    
    # AI / LLM Configuration
    PRIMARY_LLM_PROVIDER: str = os.getenv("PRIMARY_LLM_PROVIDER", "gemini")
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    GEMINI_MODEL: str = os.getenv("GEMINI_MODEL", "gemini-flash-lite-latest")
    
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    OPENAI_MODEL: str = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    
    OLLAMA_BASE_URL: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    OLLAMA_MODEL: str = os.getenv("OLLAMA_MODEL", "llama3")
    
    # Rate Limiting
    MAX_MESSAGES_PER_MINUTE: int = 30


settings = Settings()

