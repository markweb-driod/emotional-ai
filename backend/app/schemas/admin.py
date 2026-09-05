from pydantic import BaseModel, ConfigDict
from typing import List, Dict, Optional, Any
from datetime import datetime


class DashboardStats(BaseModel):
    total_users: int
    total_conversations: int
    total_messages: int
    total_crisis_events: int
    open_crisis_events: int
    verified_resources_count: int


class EmotionDistributionItem(BaseModel):
    emotion: str
    count: int
    percentage: float


class RiskDistributionItem(BaseModel):
    risk_level: str
    count: int
    percentage: float


class DashboardAnalytics(BaseModel):
    stats: DashboardStats
    emotion_distribution: List[EmotionDistributionItem]
    risk_distribution: List[RiskDistributionItem]
    recent_activity_timeline: List[Dict[str, Any]]


class CrisisEventOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    user_id: Optional[str]
    user_email_masked: Optional[str]
    conversation_id: Optional[str]
    risk_level: str
    trigger_snippet: Optional[str]
    status: str
    resolution_notes: Optional[str]
    triggered_at: datetime
    resolved_at: Optional[datetime]


class CrisisEventUpdate(BaseModel):
    status: str  # "open", "acknowledged", "resolved"
    resolution_notes: Optional[str] = None


class AuditLogOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    user_id: Optional[str]
    event_type: str
    ip_address: Optional[str]
    details: Optional[str]
    timestamp: datetime
