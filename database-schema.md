# Database Schema - SQLite

## Complaint Model

```python
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Text

class Complaint(Base):
    __tablename__ = "complaints"
    
    id = Column(Integer, primary_key=True, index=True)
    complaint_id = Column(String, unique=True, index=True, nullable=False)  # e.g., CV-1024
    category = Column(String, nullable=False)  # e.g., "Projector", "Lighting", "Water", "Cleanliness"
    description = Column(Text, nullable=False)
    building = Column(String, nullable=False)  # e.g., "Block B"
    room = Column(String, nullable=False)  # e.g., "204"
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    status = Column(String, default="pending", nullable=False)  # pending, in_progress, resolved
    confirmation_record = Column(Text, nullable=True)  # JSON string for confirmation tracking
```

## Unique Complaint ID Generation
- Format: `CV-{sequence}` where sequence starts at 1000 and increments
- Generated at submission time, guaranteed unique via database constraint

## Indexes
- `ix_complaints_complaint_id` - for tracking lookups
- `ix_complaints_status` - for status queries
- `ix_complaints_created_at` - for sorting by date