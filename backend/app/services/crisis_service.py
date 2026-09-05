"""Crisis Service.
Handles logging of high-risk crisis events, escalation tracking, and audit logging.
"""

from typing import List, Optional
from datetime import datetime, timezone
from sqlalchemy.orm import Session
from app.db.models import CrisisEvent, User, AuditLog


class CrisisService:
    @staticmethod
    def record_crisis_event(
        db: Session,
        user_id: str,
        conversation_id: str,
        risk_level: str,
        trigger_snippet: str
    ) -> CrisisEvent:
        """Records a new crisis escalation event and logs to audit trail."""
        event = CrisisEvent(
            user_id=user_id,
            conversation_id=conversation_id,
            risk_level=risk_level,
            trigger_snippet=trigger_snippet,
            status="open",
            triggered_at=datetime.now(timezone.utc)
        )
        db.add(event)

        # Record audit log
        audit = AuditLog(
            user_id=user_id,
            event_type="CRISIS_INTERVENTION_TRIGGERED",
            details=f"Risk Level: {risk_level} triggered in conversation {conversation_id}"
        )
        db.add(audit)
        db.commit()
        db.refresh(event)
        return event

    @staticmethod
    def list_crisis_events(db: Session, status: Optional[str] = None) -> List[dict]:
        """Returns list of crisis events with privacy-respecting masked user information."""
        query = db.query(CrisisEvent, User.email).outerjoin(User, CrisisEvent.user_id == User.id)
        if status:
            query = query.filter(CrisisEvent.status == status)
        
        results = query.order_by(CrisisEvent.triggered_at.desc()).all()
        events = []
        for event, email in results:
            masked_email = None
            if email:
                parts = email.split("@")
                if len(parts) == 2:
                    name_part = parts[0]
                    masked_name = name_part[0] + "***" + (name_part[-1] if len(name_part) > 1 else "")
                    masked_email = f"{masked_name}@{parts[1]}"
                else:
                    masked_email = "***"

            events.append({
                "id": event.id,
                "user_id": event.user_id,
                "user_email_masked": masked_email or "Anonymous",
                "conversation_id": event.conversation_id,
                "risk_level": event.risk_level,
                "trigger_snippet": event.trigger_snippet,
                "status": event.status,
                "resolution_notes": event.resolution_notes,
                "triggered_at": event.triggered_at,
                "resolved_at": event.resolved_at
            })
        return events

    @staticmethod
    def update_crisis_status(
        db: Session,
        event_id: str,
        status: str,
        resolution_notes: Optional[str] = None
    ) -> Optional[CrisisEvent]:
        """Updates event status to acknowledged or resolved."""
        event = db.query(CrisisEvent).filter(CrisisEvent.id == event_id).first()
        if not event:
            return None

        event.status = status
        if resolution_notes:
            event.resolution_notes = resolution_notes
        if status == "resolved":
            event.resolved_at = datetime.now(timezone.utc)

        db.commit()
        db.refresh(event)
        return event


crisis_service = CrisisService()
