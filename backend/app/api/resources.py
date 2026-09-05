"""Crisis Resources API endpoints.
"""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.db.models import CrisisResource
from app.schemas.resources import CrisisResourceOut

router = APIRouter(prefix="/resources", tags=["Crisis Resources"])


@router.get("", response_model=List[CrisisResourceOut])
def get_crisis_resources(
    country: Optional[str] = Query(None, description="Filter by country (e.g. Nigeria, United States)"),
    category: Optional[str] = Query(None, description="Filter by category (Helpline, Hospital, Emergency)"),
    db: Session = Depends(get_db)
):
    """Retrieves verified crisis support resources, helplines, and emergency lines."""
    query = db.query(CrisisResource).filter(CrisisResource.is_verified == True)
    if country:
        query = query.filter(CrisisResource.country.ilike(f"%{country}%"))
    if category:
        query = query.filter(CrisisResource.category.ilike(f"%{category}%"))

    return query.all()


@router.get("/{resource_id}", response_model=CrisisResourceOut)
def get_resource(resource_id: str, db: Session = Depends(get_db)):
    """Retrieves details of a specific crisis resource."""
    resource = db.query(CrisisResource).filter(CrisisResource.id == resource_id).first()
    if not resource:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resource not found."
        )
    return resource
