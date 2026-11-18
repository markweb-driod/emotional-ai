"""Admin endpoints for system analytics, crisis monitoring, and resource management.
"""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.db.session import get_db
from app.db.models import User, CrisisResource, AuditLog
from app.api.deps import get_current_admin
from app.schemas.admin import (
    DashboardAnalytics,
    CrisisEventOut,
    CrisisEventUpdate,
    AuditLogOut
)
from app.schemas.resources import CrisisResourceCreate, CrisisResourceUpdate, CrisisResourceOut
from app.services.analytics_service import analytics_service
from app.services.crisis_service import crisis_service

router = APIRouter(prefix="/admin", tags=["Admin Portal"])


@router.get("/dashboard", response_model=DashboardAnalytics)
def get_dashboard_metrics(
    admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Provides high-level system analytics (user counts, emotion distributions, risk trends)."""
    return analytics_service.get_admin_dashboard_metrics(db)


@router.get("/crisis-events", response_model=List[CrisisEventOut])
def list_crisis_events(
    status: Optional[str] = Query(None, description="Filter by event status: open, acknowledged, resolved"),
    admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Retrieves crisis incidents with privacy-preserving masked user info."""
    return crisis_service.list_crisis_events(db, status=status)


@router.patch("/crisis-events/{event_id}", response_model=CrisisEventOut)
def update_crisis_event_status(
    event_id: str,
    payload: CrisisEventUpdate,
    admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Updates the status and resolution notes of a crisis event."""
    updated = crisis_service.update_crisis_status(
        db=db,
        event_id=event_id,
        status=payload.status,
        resolution_notes=payload.resolution_notes
    )
    if not updated:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Crisis event not found."
        )

    # Log admin resolution action
    audit = AuditLog(
        user_id=admin.id,
        event_type="ADMIN_CRISIS_STATUS_UPDATE",
        details=f"Crisis event {event_id} status changed to {payload.status}"
    )
    db.add(audit)
    db.commit()

    # Re-fetch masked representation
    events = crisis_service.list_crisis_events(db)
    matching = next((e for e in events if e["id"] == event_id), None)
    return matching


@router.post("/resources", response_model=CrisisResourceOut)
def create_resource(
    payload: CrisisResourceCreate,
    admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Adds a newly verified crisis helpline or clinic to the directory."""
    resource = CrisisResource(**payload.model_dump())
    db.add(resource)
    db.commit()
    db.refresh(resource)

    audit = AuditLog(
        user_id=admin.id,
        event_type="ADMIN_RESOURCE_CREATED",
        details=f"Created crisis resource '{resource.name}' ({resource.country})"
    )
    db.add(audit)
    db.commit()

    return resource


@router.put("/resources/{resource_id}", response_model=CrisisResourceOut)
def update_resource(
    resource_id: str,
    payload: CrisisResourceUpdate,
    admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Modifies an existing crisis resource."""
    resource = db.query(CrisisResource).filter(CrisisResource.id == resource_id).first()
    if not resource:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resource not found."
        )

    for field, val in payload.model_dump(exclude_unset=True).items():
        setattr(resource, field, val)

    db.commit()
    db.refresh(resource)
    return resource


@router.delete("/resources/{resource_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_resource(
    resource_id: str,
    admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Deletes a crisis resource from the directory."""
    resource = db.query(CrisisResource).filter(CrisisResource.id == resource_id).first()
    if not resource:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resource not found."
        )

    db.delete(resource)
    db.commit()
    return None


@router.get("/audit-logs", response_model=List[AuditLogOut])
def get_audit_logs(
    limit: int = Query(50, le=200),
    admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Provides security audit log trail."""
    logs = db.query(AuditLog).order_by(desc(AuditLog.timestamp)).limit(limit).all()
    return logs


@router.get("/ai-config")
def get_ai_config(admin: User = Depends(get_current_admin)):
    """Returns status of connected LLM engines."""
    import os
    from app.core.config import settings

    gemini_key = os.getenv("GEMINI_API_KEY") or settings.GEMINI_API_KEY
    openai_key = os.getenv("OPENAI_API_KEY") or settings.OPENAI_API_KEY

    active_provider = "Autonomous ReAct Agent (Offline)"
    if gemini_key:
        active_provider = f"Google Gemini ({settings.GEMINI_MODEL})"
    elif openai_key:
        active_provider = f"OpenAI ({settings.OPENAI_MODEL})"

    return {
        "active_provider": active_provider,
        "gemini_configured": bool(gemini_key),
        "gemini_masked_key": f"{gemini_key[:4]}...{gemini_key[-4:]}" if len(gemini_key) > 8 else ("Configured" if gemini_key else "Not set"),
        "openai_configured": bool(openai_key),
        "openai_masked_key": f"{openai_key[:4]}...{openai_key[-4:]}" if len(openai_key) > 8 else ("Configured" if openai_key else "Not set"),
        "react_agent_status": "Active & Ready"
    }


@router.post("/ai-config")
def update_ai_config(
    payload: dict,
    admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Allows administrators to configure live API keys for Gemini or OpenAI."""
    import os
    from app.core.config import settings, BASE_DIR
    from dotenv import set_key

    env_file = BASE_DIR / ".env"

    if "gemini_api_key" in payload and payload["gemini_api_key"]:
        key = payload["gemini_api_key"].strip()
        os.environ["GEMINI_API_KEY"] = key
        settings.GEMINI_API_KEY = key
        try:
            if env_file.exists():
                set_key(str(env_file), "GEMINI_API_KEY", key)
        except Exception as e:
            print(f"[!] Could not persist GEMINI_API_KEY to .env: {e}")

    if "openai_api_key" in payload and payload["openai_api_key"]:
        key = payload["openai_api_key"].strip()
        os.environ["OPENAI_API_KEY"] = key
        settings.OPENAI_API_KEY = key
        try:
            if env_file.exists():
                set_key(str(env_file), "OPENAI_API_KEY", key)
        except Exception as e:
            print(f"[!] Could not persist OPENAI_API_KEY to .env: {e}")

    audit = AuditLog(
        user_id=admin.id,
        event_type="ADMIN_AI_CONFIG_UPDATED",
        details="Updated LLM Provider credentials and persisted to .env"
    )
    db.add(audit)
    db.commit()

    return {"status": "success", "message": "AI configuration updated and saved to .env successfully."}
