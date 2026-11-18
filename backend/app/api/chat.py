"""Chat endpoints: conversations, messaging, and user well-being insights.
"""

import json
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.db.session import get_db
from app.db.models import User, Conversation, Message, EmotionResult, RiskAssessment
from app.api.deps import get_current_user
from app.schemas.chat import (
    MessageRequest,
    MessageResponse,
    ConversationOut,
    ConversationDetail,
    MessageHistoryItem
)
from app.services.conversation_service import conversation_service
from app.services.analytics_service import analytics_service

router = APIRouter(prefix="/chat", tags=["Chat & Conversations"])


@router.post("/message", response_model=MessageResponse)
def send_message(
    payload: MessageRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Processes incoming chat message through ML models, safety layer, and response generator."""
    if not payload.message or not payload.message.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Message content cannot be empty."
        )

    return conversation_service.process_user_message(
        db=db,
        user=current_user,
        conversation_id=payload.conversation_id,
        user_text=payload.message.strip()
    )


@router.get("/conversations", response_model=List[ConversationOut])
def get_user_conversations(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Returns all conversations for the authenticated user."""
    convos = (
        db.query(Conversation)
        .filter(Conversation.user_id == current_user.id)
        .order_by(desc(Conversation.started_at))
        .all()
    )
    results = []
    for c in convos:
        msg_count = db.query(Message).filter(Message.conversation_id == c.id).count()
        results.append(
            ConversationOut(
                id=c.id,
                title=c.title,
                started_at=c.started_at,
                message_count=msg_count
            )
        )
    return results


@router.get("/conversations/{conversation_id}", response_model=ConversationDetail)
def get_conversation_history(
    conversation_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Retrieves full conversation history with emotion and risk assessment metadata."""
    convo = (
        db.query(Conversation)
        .filter(Conversation.id == conversation_id, Conversation.user_id == current_user.id)
        .first()
    )
    if not convo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found."
        )

    messages = (
        db.query(Message)
        .filter(Message.conversation_id == conversation_id)
        .order_by(Message.timestamp.asc())
        .all()
    )

    items = []
    for m in messages:
        em = m.emotion_result.emotion if m.emotion_result else None
        rl = m.risk_assessment.risk_level if m.risk_assessment else None
        trace = None
        if m.metadata_json:
            try:
                trace = json.loads(m.metadata_json)
            except Exception:
                pass
        items.append(
            MessageHistoryItem(
                id=m.id,
                sender=m.sender,
                content=m.content,
                timestamp=m.timestamp,
                emotion=em,
                risk_level=rl,
                agent_trace=trace
            )
        )

    return ConversationDetail(
        id=convo.id,
        title=convo.title,
        started_at=convo.started_at,
        messages=items
    )


@router.delete("/conversations/{conversation_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_conversation(
    conversation_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Permanently deletes a conversation to support user privacy and data retention controls."""
    convo = (
        db.query(Conversation)
        .filter(Conversation.id == conversation_id, Conversation.user_id == current_user.id)
        .first()
    )
    if not convo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found."
        )

    db.delete(convo)
    db.commit()
    return None


@router.get("/insights")
def get_personal_insights(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Returns user's personal well-being mood trends and emotional distribution."""
    return analytics_service.get_user_wellbeing_insights(db, current_user.id)
