from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime


class MessageRequest(BaseModel):
    conversation_id: Optional[str] = None
    message: str


class ResourceBrief(BaseModel):
    id: str
    name: str
    category: str
    phone: str
    country: str
    availability: str


class CrisisProtocolData(BaseModel):
    level: int
    risk_level: str
    message: str
    immediate_actions: List[str]
    emergency_contacts: List[ResourceBrief]
    grounding_offered: bool


class AgentTraceData(BaseModel):
    thought_process: str
    tools_invoked: List[Dict[str, Any]]
    cognitive_distortions: List[str]
    provider_used: str
    model_name: str
    selected_grounding: Optional[str] = None


class MessageResponse(BaseModel):
    message_id: str
    conversation_id: str
    response: str
    emotion: str
    emotion_confidence: float
    risk_level: str
    risk_score: float
    crisis_triggered: bool
    crisis_protocol: Optional[CrisisProtocolData] = None
    agent_trace: Optional[AgentTraceData] = None
    timestamp: datetime


class MessageHistoryItem(BaseModel):
    id: str
    sender: str
    content: str
    timestamp: datetime
    emotion: Optional[str] = None
    risk_level: Optional[str] = None
    agent_trace: Optional[AgentTraceData] = None


class ConversationOut(BaseModel):
    id: str
    title: str
    started_at: datetime
    message_count: int


class ConversationDetail(BaseModel):
    id: str
    title: str
    started_at: datetime
    messages: List[MessageHistoryItem]
