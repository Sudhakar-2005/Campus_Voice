# CampusVoice Architecture

## Problem Statement
Students need a simple way to report campus maintenance issues (broken projectors, leaks, faulty AC, etc.) through natural voice conversations, without needing to fill out forms or navigate web interfaces.

## User Journey

1. Student opens CampusVoice web app
2. Clicks microphone to start listening
3. Speaks complaint (e.g., "Our classroom projector isn't working")
4. Agent responds and asks for building/room
5. Student provides location (e.g., "Block B, Room 204")
6. Agent asks how long it's been happening
7. Student responds (e.g., "Since yesterday")
8. Agent presents summary for confirmation
9. Student confirms submission
10. Agent confirms registration with tracking ID
11. Student can track complaint status later

## System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                      CAMPUSVOICE APP                           │
│                                                                  │
│  ┌─────────────────┐    ┌────────────────────────────────┐    │
│  │  Frontend       │    │  Backend (FastAPI + SQLite)    │    │
│  │  (Static HTML + JavaScript) │ ↔ │  REST API endpoints              │    │
│  │                 │    │  ┌─────────────────────────┐    │    │
│  │  Voice Input    │ → │  │  SQLAlchemy Models      │    │    │
│  │  Voice Output   │ ← │  │  Complaint model        │    │    │
│  │  Conversation   │    │  │  Status tracking        │    │    │
│  └─────────────────┘    │  └─────────────────────────┘    │    │
│                         │                                     │    │
│                         │                                     │    │
│                         ▼                                     │    │
│                 ┌─────────────────────────────┐              │    │
│                 │  Conversation Intelligence  │              │    │
│                 │  - Intent recognition       │              │    │
│                 │  - Information extraction   │              │    │
│                 │  - Follow-up questions      │              │    │
│                 │  - State management         │              │    │
│                 └─────────────────────────────┘              │    │
│                                                                  │
│                 ┌─────────────────────────────┐              │    │
│                 │  LLM Provider (isolated)      │              │    │
│                 │  - Never executes SQL directly│              │    │
│                 │  - Returns structured data    │              │    │
│                 └─────────────────────────────┘              │    │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘