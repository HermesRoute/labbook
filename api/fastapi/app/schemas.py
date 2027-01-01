from __future__ import annotations

from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel

class SessionCreate(BaseModel):
    date: date
    hours: float
    type: str
    ref_name: str
    notes: Optional[str] = None

class SessionRead(BaseModel):
    id: str
    date: date
    hours: float
    type: str
    ref_name: str
    notes: Optional[str] = None
    created_at: datetime

    model_config = {"from_attributes": True, "coerce_numbers_to_str": True}

class CertCreate(BaseModel):
    name: str
    category: str
    status: Optional[str] = "planned"
    start_date: Optional[date] = None
    completed_date: Optional[date] = None
    total_hours: float = 0.0
    vendor_url: Optional[str] = None

class CertRead(BaseModel):
    id: str
    name: str
    category: str
    status: str
    start_date: Optional[date] = None
    completed_date: Optional[date] = None
    total_hours: float
    vendor_url: Optional[str] = None

    model_config = {"from_attributes": True, "coerce_numbers_to_str": True}

class CertUpdate(BaseModel):
    name: Optional[str] = None
    category: Optional[str] = None
    status: Optional[str] = None
    start_date: Optional[date] = None
    completed_date: Optional[date] = None
    vendor_url: Optional[str] = None

class ProjectCreate(BaseModel):
    name: str
    description: str
    status: Optional[str] = "active"
    start_date: Optional[date] = None
    completed_date: Optional[date] = None
    total_hours: float = 0.0
    github_url: Optional[str] = None

class ProjectRead(BaseModel):
    id: str
    name: str
    description: str
    status: str
    start_date: Optional[date] = None
    completed_date: Optional[date] = None
    total_hours: float
    github_url: Optional[str] = None

    model_config = {"from_attributes": True, "coerce_numbers_to_str": True}

class ProjectUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None
    start_date: Optional[date] = None
    completed_date: Optional[date] = None
    github_url: Optional[str] = None