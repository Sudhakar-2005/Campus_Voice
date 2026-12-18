"""SQLAlchemy models for CampusVoice."""

from sqlalchemy import Column, Integer, String, Text, DateTime
from datetime import datetime, timezone
from .database import Base


class Complaint(Base):
    __tablename__ = "complaints"

    id = Column(Integer, primary_key=True, index=True)
    complaint_id = Column(String, unique=True, index=True, nullable=False)
    category = Column(String, nullable=False)
    description = Column(Text, nullable=False)
    building = Column(String, nullable=False)
    room = Column(String, nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    status = Column(String, default="pending", nullable=False)
    duration = Column(String, nullable=True)  # Student-reported issue duration
    confirmation_record = Column(String, nullable=True)  # JSON string


class ComplaintIdSequence(Base):
    """Persistent sequence for atomic tracking ID allocation.

    Stores the next numeric value to append to the 'CV-' prefix.
    Singleton row (id=1) is initialized from the highest existing
    complaint ID at startup. The value never decreases, even when
    complaints are deleted.
    """

    __tablename__ = "complaint_id_sequence"

    id = Column(Integer, primary_key=True)
    next_number = Column(Integer, nullable=False)