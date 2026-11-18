"""Conversation service orchestrating chat flow, ML predictions, safety triage, and persistence.
"""

from typing import List, Optional, Dict, Any
from datetime import datetime, timezone
import json
from sqlalchemy.orm import Session

from app.db.models import (
    Conversation,
    Message,
    EmotionResult,
    RiskAssessment,
    User,
    CrisisResource
)
from app.ml.classifier_service import ml_service
from app.ai.decision_engine import decision_engine
from app.ai.response_generator import response_generator
from app.ai.agent import therapeutic_agent
from app.services.crisis_service import crisis_service
from app.schemas.chat import MessageResponse, CrisisProtocolData, ResourceBrief, AgentTraceData


class ConversationService:
    def get_or_create_conversation(
        self,
        db: Session,
        user_id: str,
        conversation_id: Optional[str] = None,
        initial_title: Optional[str] = None
    ) -> Conversation:
        """Finds existing user conversation or creates a fresh session."""
        if conversation_id:
            convo = db.query(Conversation).filter(
                Conversation.id == conversation_id,
                Conversation.user_id == user_id
            ).first()
            if convo:
                return convo

        new_convo = Conversation(
            user_id=user_id,
            title=initial_title[:60] if initial_title else "New Conversation"
        )
        db.add(new_convo)
        db.commit()
        db.refresh(new_convo)
        return new_convo

    def process_user_message(
        self,
        db: Session,
        user: User,
        conversation_id: Optional[str],
        user_text: str
    ) -> MessageResponse:
        """Full pipeline:
        1. Ensure conversation exists.
        2. ML Emotion Detection & Crisis Risk Assessment.
        3. Retrieve crisis resources for decision engine.
        4. Evaluate decision engine rules (Levels 0 - 3).
        5. Trigger crisis escalation event if High or Critical.
        6. Generate therapeutic response.
        7. Persist messages and analysis to database.
        """
        # Truncate title for new conversations
        title = user_text[:40] + ("..." if len(user_text) > 40 else "")
        convo = self.get_or_create_conversation(db, user.id, conversation_id, initial_title=title)

        # 1. ML Analysis
        emotion_data = ml_service.predict_emotion(user_text)
        crisis_data = ml_service.predict_crisis(user_text)

        emotion_name = emotion_data["emotion"]
        emotion_conf = emotion_data["confidence"]
        risk_level = crisis_data["risk_level"]
        risk_score = crisis_data["risk_score"]

        # 2. Get active crisis resources for response
        resources = db.query(CrisisResource).filter(CrisisResource.is_verified == True).all()

        # 3. Decision Engine Strategy
        strategy = decision_engine.evaluate_strategy(risk_level, risk_score, emotion_name, resources)

        # 4. Handle Crisis Event Logging if Level >= 2 (HIGH or CRITICAL)
        if crisis_data["level"] >= 2 or risk_level in ["HIGH", "CRITICAL"]:
            snippet = user_text[:200]
            crisis_service.record_crisis_event(
                db=db,
                user_id=user.id,
                conversation_id=convo.id,
                risk_level=risk_level,
                trigger_snippet=snippet
            )

        # 5. Fetch past messages context
        past_msgs = db.query(Message).filter(
            Message.conversation_id == convo.id
        ).order_by(Message.timestamp.desc()).limit(6).all()
        history = [
            {"sender": m.sender, "content": m.content}
            for m in reversed(past_msgs)
        ]

        # 6. Generate Response via Autonomous Therapeutic Agent
        agent_result = therapeutic_agent.run(
            db=db,
            user_message=user_text,
            emotion=emotion_name,
            emotion_confidence=emotion_conf,
            strategy=strategy,
            conversation_history=history,
            country="Nigeria"
        )
        assistant_reply = agent_result["response"]
        agent_trace_data = agent_result.get("agent_trace")

        # 7. Persist to Database
        # User Message
        user_msg = Message(
            conversation_id=convo.id,
            sender="user",
            content=user_text,
            timestamp=datetime.now(timezone.utc)
        )
        db.add(user_msg)
        db.flush()

        # Emotion Result
        e_result = EmotionResult(
            message_id=user_msg.id,
            emotion=emotion_name,
            confidence=emotion_conf
        )
        db.add(e_result)

        # Risk Assessment
        r_result = RiskAssessment(
            message_id=user_msg.id,
            risk_level=risk_level,
            risk_score=risk_score,
            detected_triggers=",".join(crisis_data.get("triggers", []))
        )
        db.add(r_result)

        # Assistant Message
        assistant_msg = Message(
            conversation_id=convo.id,
            sender="assistant",
            content=assistant_reply,
            timestamp=datetime.now(timezone.utc),
            metadata_json=json.dumps(agent_trace_data) if agent_trace_data else None
        )
        db.add(assistant_msg)
        db.commit()
        db.refresh(assistant_msg)

        # Prepare Crisis Protocol payload if triggered
        crisis_protocol_obj = None
        if strategy["action"] in ["CRISIS_PROTOCOL", "SAFETY_FOCUSED_SUPPORT"]:
            contacts_brief = [
                ResourceBrief(
                    id=c["id"],
                    name=c["name"],
                    category=c["category"],
                    phone=c["phone"],
                    country=c["country"],
                    availability=c["availability"]
                )
                for c in strategy.get("emergency_contacts", [])
            ]
            crisis_protocol_obj = CrisisProtocolData(
                level=strategy["level"],
                risk_level=strategy["risk_level"],
                message=strategy["message"],
                immediate_actions=strategy["immediate_actions"],
                emergency_contacts=contacts_brief,
                grounding_offered=strategy["grounding_offered"]
            )

        agent_trace_obj = None
        if agent_trace_data:
            agent_trace_obj = AgentTraceData(
                thought_process=agent_trace_data["thought_process"],
                tools_invoked=agent_trace_data["tools_invoked"],
                cognitive_distortions=agent_trace_data["cognitive_distortions"],
                provider_used=agent_trace_data["provider_used"],
                model_name=agent_trace_data["model_name"],
                selected_grounding=agent_trace_data.get("selected_grounding")
            )

        return MessageResponse(
            message_id=assistant_msg.id,
            conversation_id=convo.id,
            response=assistant_reply,
            emotion=emotion_name,
            emotion_confidence=emotion_conf,
            risk_level=risk_level,
            risk_score=risk_score,
            crisis_triggered=(strategy["level"] >= 2),
            crisis_protocol=crisis_protocol_obj,
            agent_trace=agent_trace_obj,
            timestamp=assistant_msg.timestamp
        )


conversation_service = ConversationService()
