"""API routes for CampusVoice."""

from fastapi import APIRouter, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import select, func

from . import models, schemas
from .database import SessionLocal


router = APIRouter(prefix="/complaints", tags=["complaints"])


def get_db():
    """Dependency to get database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/", response_model=schemas.ComplaintResponse, status_code=201)
def create_complaint(payload: schemas.ComplaintCreate, db_session: object = None):
    """Create a new complaint with atomic tracking ID allocation.

    Sequence allocation and complaint insertion are performed within a single
    database transaction (via db.begin()) so that a failed persistence
    automatically rolls back the sequence advancement, preventing skipped or
    duplicate tracking IDs.

    The UNIQUE constraint on complaint_id remains the ultimate safeguard
    against duplicate IDs even if concurrent writes occur.
    """
    db = db_session if db_session else SessionLocal()

    # Begin a transactional block so that sequence allocation and complaint
    # insertion are treated as one unit of work.  If any exception occurs
    # within the block the session rolls back, undoing both the sequence
    # advancement and the complaint insert.
    with db.begin():
        # ---- Atomic tracking ID allocation via persistent sequence ----
        # Lock the sequence row, read next_number, and use it directly as the
        # numeric part of the new complaint ID.  The db.begin() context
        # ensures that the subsequent INSERT is part of the same transaction,
        # so a rollback undoes both changes.
        sequence_row = db.execute(
            select(models.ComplaintIdSequence).with_for_update()
        ).scalar_one()
        new_number = sequence_row.next_number
        sequence_row.next_number = new_number + 1
        complaint_id = f"CV-{new_number}"

        # Validate required fields are not empty or whitespace-only
        if not payload.category or not payload.category.strip():
            raise HTTPException(
                status_code=400,
                detail="Category is required and cannot be empty",
            )
        if not payload.building or not payload.building.strip():
            raise HTTPException(
                status_code=400,
                detail="Building is required and cannot be empty",
            )
        if not payload.room or not payload.room.strip():
            raise HTTPException(
                status_code=400,
                detail="Room is required and cannot be empty",
            )

        complaint = models.Complaint(
            complaint_id=complaint_id,
            category=payload.category,
            description=payload.description,
            building=payload.building,
            room=payload.room,
            status="pending",
            duration=payload.duration,
        )

        db.add(complaint)

    # Transaction committed successfully (no exception -> commit).
    # At this point the complaint_id is guaranteed to be unique because
    # the UNIQUE constraint is checked at commit time; if a duplicate were
    # inserted the commit would raise an IntegrityError which propagates up.

    return schemas.ComplaintResponse(
        complaint_id=complaint.complaint_id,
        category=complaint.category,
        description=complaint.description,
        building=complaint.building,
        room=complaint.room,
        status=complaint.status,
        created_at=complaint.created_at,
        duration=complaint.duration,
        confirmation_record=complaint.confirmation_record,
    )


@router.get("/{complaint_id}", response_model=schemas.ComplaintResponse)
def get_complaint(complaint_id: str, db_session: object = None):
    """Retrieve a complaint by ID."""
    db = db_session if db_session else SessionLocal()

    complaint = db.scalar(
        select(models.Complaint).where(models.Complaint.complaint_id == complaint_id)
    )

    if not complaint:
        raise HTTPException(
            status_code=404,
            detail=f"Complaint {complaint_id} not found",
        )

    return schemas.ComplaintResponse(
        complaint_id=complaint.complaint_id,
        category=complaint.category,
        description=complaint.description,
        building=complaint.building,
        room=complaint.room,
        status=complaint.status,
        created_at=complaint.created_at,
        duration=complaint.duration,
        confirmation_record=complaint.confirmation_record,
    )


@router.get("/", response_model=list[schemas.ComplaintListItem])
def list_complaints(
    db_session: object = None,
    search: str = Query(default=None, description="Search by tracking ID"),
    category: str = Query(default=None, description="Filter by category"),
    building: str = Query(default=None, description="Filter by building"),
    status: str = Query(default=None, description="Filter by status"),
):
    """List all complaints with optional filtering."""
    db = db_session if db_session else SessionLocal()

    query = select(models.Complaint)

    # Apply filters
    if search:
        query = query.where(models.Complaint.complaint_id.ilike(f"%{search}%"))
    if category:
        query = query.where(models.Complaint.category == category)
    if building:
        query = query.where(models.Complaint.building == building)
    if status:
        query = query.where(models.Complaint.status == status)

    query = query.order_by(models.Complaint.created_at.desc())

    complaints = db.scalars(query).all()

    return [
        schemas.ComplaintListItem(
            complaint_id=c.complaint_id,
            category=c.category,
            description=c.description,
            building=c.building,
            room=c.room,
            status=c.status,
            created_at=c.created_at,
            duration=c.duration,
        )
        for c in complaints
    ]


@router.put("/{complaint_id}", response_model=schemas.ComplaintResponse)
def update_complaint_status(
    complaint_id: str,
    status: str = Query(..., description="New status value"),
    db_session: object = None,
):
    """Update complaint status with validation."""
    db = db_session if db_session else SessionLocal()

    # Allowed status values
    allowed_statuses = ["pending", "in_progress", "resolved"]

    if status not in allowed_statuses:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid status. Allowed values: {', '.join(allowed_statuses)}",
        )

    complaint = db.scalar(
        select(models.Complaint).where(models.Complaint.complaint_id == complaint_id)
    )

    if not complaint:
        raise HTTPException(
            status_code=404,
            detail=f"Complaint {complaint_id} not found",
        )

    # Update status
    complaint.status = status
    db.commit()
    db.refresh(complaint)

    return schemas.ComplaintResponse(
        complaint_id=complaint.complaint_id,
        category=complaint.category,
        description=complaint.description,
        building=complaint.building,
        room=complaint.room,
        status=complaint.status,
        created_at=complaint.created_at,
        confirmation_record=complaint.confirmation_record,
    )