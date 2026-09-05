"""Analytics service.
Computes aggregated metrics, emotion distributions, and risk trends for the Admin Dashboard.
"""

from typing import Dict, Any, List
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.db.models import (
    User,
    Conversation,
    Message,
    EmotionResult,
    RiskAssessment,
    CrisisEvent,
    CrisisResource
)


class AnalyticsService:
    @staticmethod
    def get_admin_dashboard_metrics(db: Session) -> Dict[str, Any]:
        """Calculates system-wide aggregates and distributions."""
        total_users = db.query(User).count()
        total_conversations = db.query(Conversation).count()
        total_messages = db.query(Message).count()
        total_crisis_events = db.query(CrisisEvent).count()
        open_crisis_events = db.query(CrisisEvent).filter(CrisisEvent.status == "open").count()
        verified_resources = db.query(CrisisResource).filter(CrisisResource.is_verified == True).count()

        # Emotion distribution
        total_emotions = db.query(EmotionResult).count()
        emotion_counts = (
            db.query(EmotionResult.emotion, func.count(EmotionResult.id))
            .group_by(EmotionResult.emotion)
            .all()
        )
        emotion_dist: List[Dict[str, Any]] = []
        for em, count in emotion_counts:
            pct = round((count / total_emotions) * 100, 1) if total_emotions > 0 else 0
            emotion_dist.append({"emotion": em, "count": count, "percentage": pct})

        # Ensure all standard emotions are represented even if count is 0
        standard_emotions = ["joy", "sadness", "anger", "fear", "anxiety", "stress", "loneliness", "neutral", "distress"]
        present_emotions = {item["emotion"] for item in emotion_dist}
        for se in standard_emotions:
            if se not in present_emotions:
                emotion_dist.append({"emotion": se, "count": 0, "percentage": 0.0})

        # Risk distribution
        total_risks = db.query(RiskAssessment).count()
        risk_counts = (
            db.query(RiskAssessment.risk_level, func.count(RiskAssessment.id))
            .group_by(RiskAssessment.risk_level)
            .all()
        )
        risk_dist: List[Dict[str, Any]] = []
        for rl, count in risk_counts:
            pct = round((count / total_risks) * 100, 1) if total_risks > 0 else 0
            risk_dist.append({"risk_level": rl, "count": count, "percentage": pct})

        for sr in ["LOW", "MODERATE", "HIGH", "CRITICAL"]:
            if not any(item["risk_level"] == sr for item in risk_dist):
                risk_dist.append({"risk_level": sr, "count": 0, "percentage": 0.0})

        return {
            "stats": {
                "total_users": total_users,
                "total_conversations": total_conversations,
                "total_messages": total_messages,
                "total_crisis_events": total_crisis_events,
                "open_crisis_events": open_crisis_events,
                "verified_resources_count": verified_resources,
            },
            "emotion_distribution": sorted(emotion_dist, key=lambda x: x["count"], reverse=True),
            "risk_distribution": risk_dist,
            "recent_activity_timeline": []
        }

    @staticmethod
    def get_user_wellbeing_insights(db: Session, user_id: str) -> Dict[str, Any]:
        """Calculates personalized mood history and emotional distribution for an individual user."""
        convo_ids = [c.id for c in db.query(Conversation.id).filter(Conversation.user_id == user_id).all()]
        if not convo_ids:
            return {"total_messages": 0, "emotion_summary": [], "recent_moods": []}

        user_messages = (
            db.query(Message.id, Message.timestamp, EmotionResult.emotion, EmotionResult.confidence)
            .join(EmotionResult, Message.id == EmotionResult.message_id)
            .filter(Message.conversation_id.in_(convo_ids), Message.sender == "user")
            .order_by(Message.timestamp.desc())
            .limit(30)
            .all()
        )

        recent_moods = [
            {
                "timestamp": item.timestamp.isoformat(),
                "emotion": item.emotion,
                "confidence": item.confidence
            }
            for item in user_messages
        ]

        # Emotion counts for user
        counts: Dict[str, int] = {}
        for item in user_messages:
            counts[item.emotion] = counts.get(item.emotion, 0) + 1

        summary = [{"emotion": k, "count": v} for k, v in counts.items()]

        return {
            "total_messages": len(user_messages),
            "emotion_summary": sorted(summary, key=lambda x: x["count"], reverse=True),
            "recent_moods": recent_moods
        }


analytics_service = AnalyticsService()
