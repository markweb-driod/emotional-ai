"""SQLAlchemy database models for Emotional AI System.
"""

from datetime import datetime, timezone
import uuid
from sqlalchemy import (
    Column,
    String,
    Integer,
    Float,
    Boolean,
    DateTime,
    ForeignKey,
    Text
)
from sqlalchemy.orm import relationship
from app.db.base import Base


def generate_uuid() -> str:
    return str(uuid.uuid4())


class User(Base):
    __tablename__ = "users"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=True, default="Anonymous User")
    role = Column(String(32), default="user", nullable=False)  # "user" or "admin"
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    conversations = relationship("Conversation", back_populates="user", cascade="all, delete-orphan")
    crisis_events = relationship("CrisisEvent", back_populates="user")
    audit_logs = relationship("AuditLog", back_populates="user")


class Conversation(Base):
    __tablename__ = "conversations"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False, index=True)
    title = Column(String(255), default="New Conversation")
    started_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    ended_at = Column(DateTime, nullable=True)

    user = relationship("User", back_populates="conversations")
    messages = relationship("Message", back_populates="conversation", cascade="all, delete-orphan", order_by="Message.timestamp")


class Message(Base):
    __tablename__ = "messages"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    conversation_id = Column(String(36), ForeignKey("conversations.id"), nullable=False, index=True)
    sender = Column(String(32), nullable=False)  # "user", "assistant", "system"
    content = Column(Text, nullable=False)
    timestamp = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    metadata_json = Column(Text, nullable=True)

    conversation = relationship("Conversation", back_populates="messages")
    emotion_result = relationship("EmotionResult", back_populates="message", uselist=False, cascade="all, delete-orphan")
    risk_assessment = relationship("RiskAssessment", back_populates="message", uselist=False, cascade="all, delete-orphan")


class EmotionResult(Base):
    __tablename__ = "emotion_results"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    message_id = Column(String(36), ForeignKey("messages.id"), nullable=False, index=True)
    emotion = Column(String(64), nullable=False)  # joy, sadness, anger, fear, anxiety, stress, loneliness, neutral, distress
    confidence = Column(Float, nullable=False)

    message = relationship("Message", back_populates="emotion_result")


class RiskAssessment(Base):
    __tablename__ = "risk_assessments"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    message_id = Column(String(36), ForeignKey("messages.id"), nullable=False, index=True)
    risk_level = Column(String(32), nullable=False)  # LOW, MODERATE, HIGH, CRITICAL
    risk_score = Column(Float, nullable=False)  # 0.0 - 1.0
    detected_triggers = Column(Text, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    message = relationship("Message", back_populates="risk_assessment")


class CrisisEvent(Base):
    __tablename__ = "crisis_events"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    user_id = Column(String(36), ForeignKey("users.id"), nullable=True, index=True)
    conversation_id = Column(String(36), ForeignKey("conversations.id"), nullable=True, index=True)
    risk_level = Column(String(32), nullable=False)  # HIGH or CRITICAL
    trigger_snippet = Column(Text, nullable=True)
    status = Column(String(32), default="open", nullable=False)  # "open", "acknowledged", "resolved"
    resolution_notes = Column(Text, nullable=True)
    triggered_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    resolved_at = Column(DateTime, nullable=True)

    user = relationship("User", back_populates="crisis_events")


class CrisisResource(Base):
    __tablename__ = "resources"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    name = Column(String(255), nullable=False)
    category = Column(String(64), nullable=False)  # Helpline, Hospital, Counseling, Emergency, Teletherapy
    phone = Column(String(64), nullable=False)
    email = Column(String(128), nullable=True)
    website = Column(String(255), nullable=True)
    location = Column(String(255), nullable=True)
    country = Column(String(64), default="Nigeria", nullable=False)  # Nigeria, International, etc.
    availability = Column(String(64), default="24/7", nullable=False)
    description = Column(Text, nullable=True)
    is_verified = Column(Boolean, default=True, nullable=False)


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    user_id = Column(String(36), ForeignKey("users.id"), nullable=True, index=True)
    event_type = Column(String(64), nullable=False)  # LOGIN, REGISTER, CRISIS_TRIGGERED, ADMIN_ACTION, DATA_PURGE
    ip_address = Column(String(64), nullable=True)
    details = Column(Text, nullable=True)
    timestamp = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    user = relationship("User", back_populates="audit_logs")
