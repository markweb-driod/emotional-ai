from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import datetime


class CrisisResourceCreate(BaseModel):
    name: str
    category: str
    phone: str
    email: Optional[str] = None
    website: Optional[str] = None
    location: Optional[str] = None
    country: str = "Nigeria"
    availability: str = "24/7"
    description: Optional[str] = None
    is_verified: bool = True


class CrisisResourceUpdate(BaseModel):
    name: Optional[str] = None
    category: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    website: Optional[str] = None
    location: Optional[str] = None
    country: Optional[str] = None
    availability: Optional[str] = None
    description: Optional[str] = None
    is_verified: Optional[bool] = None


class CrisisResourceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    category: str
    phone: str
    email: Optional[str]
    website: Optional[str]
    location: Optional[str]
    country: str
    availability: str
    description: Optional[str]
    is_verified: bool
