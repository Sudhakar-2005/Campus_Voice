"""Pydantic schemas for CampusVoice API."""

from typing import Optional
from datetime import datetime
from pydantic import BaseModel, Field


class ComplaintCreate(BaseModel):
    """Schema for creating a new complaint."""

    category: str = Field(default="", description="Category of complaint (e.g., Projector, Lighting, Water, Cleanliness)")
    description: str = Field(default="", description="Description of the issue")
    building: str = Field(default="", description="Building/block (e.g., Block A, Block B)")
    room: str = Field(default="", description="Room number/location")
    duration: Optional[str] = Field(default=None, description="Student-reported issue duration (e.g., 'Since yesterday', 'For 3 days')")

    model_config = {"from_attributes": True}


class ComplaintResponse(BaseModel):
    """Schema for API response with complaint data."""

    complaint_id: str
    category: str
    description: str
    building: str
    room: str
    status: str
    created_at: datetime
    duration: Optional[str] = None
    confirmation_record: Optional[str] = None

    model_config = {"from_attributes": True}


class ComplaintListItem(BaseModel):
    """Schema for list item display."""

    complaint_id: str
    category: str
    description: str
    building: str
    room: str
    status: str
    created_at: datetime
    duration: Optional[str] = None

    model_config = {"from_attributes": True}