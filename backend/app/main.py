"""Main FastAPI application for CampusVoice."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import inspect, text
from sqlalchemy.engine import Engine

from . import routes
from .database import engine, Base


def _run_schema_migration(engine: Engine) -> None:
    """Ensure the 'duration' column exists on the complaints table."""
    inspector = inspect(engine)
    columns = [col["name"] for col in inspector.get_columns("complaints")]
    if "duration" not in columns:
        with engine.begin() as conn:
            conn.execute(text("ALTER TABLE complaints ADD COLUMN duration TEXT"))


def _run_id_sequence_migration(engine: Engine) -> None:
    """Ensure the complaint_id_sequence table exists and is initialized."""
    inspector = inspect(engine)
    tables = inspector.get_table_names()
    if "complaint_id_sequence" not in tables:
        conn = engine.raw_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(
                "CREATE TABLE complaint_id_sequence ("
                "id INTEGER PRIMARY KEY, "
                "next_number INTEGER NOT NULL"
                ")"
            )
            # Initialize next_number from the highest existing complaint ID
            # SUBSTR(complaint_id, 4) extracts the numeric part from CV-1045 -> 1045
            cursor.execute(
                "INSERT INTO complaint_id_sequence (id, next_number)"
                " SELECT 1, CAST(SUBSTR(MAX(complaint_id), 4) AS INTEGER) + 1"
                " FROM complaints"
            )
            conn.commit()
        finally:
            cursor.close()
            conn.close()


app = FastAPI(
    title="CampusVoice API",
    description="AI-powered voice agent for campus maintenance complaints",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def _startup_migrations() -> None:
    _run_schema_migration(engine)
    _run_id_sequence_migration(engine)


app.include_router(routes.router)


@app.get("/")
def root():
    """Root endpoint."""
    return {"message": "CampusVoice API is running", "version": "0.1.0"}