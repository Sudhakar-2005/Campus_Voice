# CampusVoice - AI Voice Agent for Campus Maintenance

## Project Overview
CampusVoice allows students to report and track campus maintenance issues through natural voice conversations.

## Technology Stack
- **Backend**: Python, FastAPI, Pydantic, SQLite
- **Frontend**: Static HTML + JavaScript (Voice API, SpeechRecognition, SpeechSynthesis)
- **Voice**: Browser Speech Recognition/Synthesis
- **AI**: Rule-based conversation manager (no external LLM needed)

## Available Agents & Skills
- OpenCode agents: ARCHITECT, AI-ENGINEER, SECURITY-REVIEWER, PYTHON-REVIEWER, REALITY-CHECKER, MINIMAL-CHANGE-ENGINEER, CODE-REVIEWER
- Skills available via ~/.claude/skills/

## Directory Structure
```
CampusVoice/
├── backend/          # FastAPI application
│   ├── app/
│   │   ├── main.py           # FastAPI app with CORS
│   │   ├── models.py         # SQLAlchemy Complaint model
│   │   ├── schemas.py        # Pydantic schemas
│   │   ├── routes.py         # API endpoints
│   │   ├── database.py       # Database configuration
│   │   └── conversation.py   # Rule-based conversation manager
│   ├── init_db.py            # Database initialization
│   └── requirements.txt
├── frontend/             # Frontend (static HTML)
│   └── index.html            # Voice-enabled frontend
├── .env.example            # Environment variable template
├── README.md
└── CLAUDE.md