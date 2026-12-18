<div align="center">

<img src="docs/assets/campusvoice-hero.svg" alt="CampusVoice — Every campus issue deserves to be heard" width="100%">

<br>

<a href="https://github.com/Sudhakar-2005/Campus_Voice"><img src="https://img.shields.io/badge/Repository-CampusVoice-111827?style=for-the-badge&logo=github" alt="GitHub repository"></a>
<img src="https://img.shields.io/badge/Python-3.11%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python">
<img src="https://img.shields.io/badge/FastAPI-API-009688?style=for-the-badge&logo=fastapi&logoColor=white" alt="FastAPI">
<img src="https://img.shields.io/badge/SQLite-Database-003B57?style=for-the-badge&logo=sqlite&logoColor=white" alt="SQLite">
<img src="https://img.shields.io/badge/Vanilla_JS-Frontend-F7DF1E?style=for-the-badge&logo=javascript&logoColor=111827" alt="JavaScript">

<br><br>

**REPORT &nbsp; · &nbsp; TRACK &nbsp; · &nbsp; RESOLVE**

*A voice-first campus maintenance reporting prototype.*

</div>

---

## The idea

A broken projector. A leaking tap. A classroom light that stopped working.

Reporting these issues should not mean hunting for the right form or office. **CampusVoice** gives students a conversational way to describe a maintenance problem, provide its location, confirm the details, and receive a trackable complaint ID.

The project pairs a student-facing voice/text interface with a separate admin dashboard for reviewing complaints and updating their status.

## See the workflow

<img src="docs/assets/workflow.svg" alt="Student reports an issue, conversation collects details, student confirms, tracking ID is created, and admin updates status" width="100%">

### What happens?

1. **Describe the issue** — students can type or use supported browser speech input.
2. **Answer follow-up questions** — the conversation collects building, room and issue duration.
3. **Review and confirm** — the student confirms before the complaint is persisted.
4. **Receive a tracking ID** — a unique `CV-####` identifier is returned.
5. **Track and manage** — complaints can be looked up, while the admin interface can update their status.

## Product surfaces

<table>
<tr>
<td width="50%" valign="top">

### 🎙️ Student experience

- Conversational issue reporting
- Voice input and spoken responses where browser APIs are supported
- Follow-up questions for missing details
- Confirmation before saving
- Tracking ID and complaint lookup

</td>
<td width="50%" valign="top">

### 🛠️ Admin experience

- View submitted complaints
- Search by tracking ID
- Filter complaint records
- Inspect complaint details
- Update status: Pending, In Progress, Resolved

</td>
</tr>
</table>

> **Screenshots coming next:** Real student-portal and admin-dashboard screenshots should be added here. The illustrations in this README explain the product flow and architecture; they are not screenshots of the running application.

## System architecture

<img src="docs/assets/architecture.svg" alt="CampusVoice system architecture diagram" width="100%">

| Layer | Technology | Responsibility |
|---|---|---|
| Student & admin UI | HTML, CSS, JavaScript | User interaction and dashboard |
| Browser voice | Web Speech APIs | Speech recognition and speech synthesis |
| API | FastAPI | HTTP endpoints and request handling |
| Validation | Pydantic | Request and response schemas |
| Persistence | SQLAlchemy + SQLite | Complaint records and tracking sequence |
| Conversation | Python rule-based manager | Intent matching, follow-up questions and state transitions |

### A note about the “AI” label

The current conversation engine is **rule-based**. It uses keyword/pattern matching and explicit conversation states; it does not call an external LLM. Browser speech recognition and speech synthesis provide voice interaction, but they are not an AI model.

## Example conversation

```text
Student: The projector in my classroom is not working.
CampusVoice: Which building and classroom are you in?

Student: Block A.
CampusVoice: Which room number should I note?

Student: Room 204.
CampusVoice: How long has this been happening?

Student: Since yesterday.
CampusVoice: Here's the complaint summary. Would you like to submit it?

Student: Yes.
CampusVoice: Your complaint has been registered.
              Tracking ID: CV-1000
```

*Illustrative example. The returned tracking ID depends on the database's current sequence.*

## Run locally

### 1. Clone the repository

```bash
git clone https://github.com/Sudhakar-2005/Campus_Voice.git
cd Campus_Voice
```

### 2. Install backend dependencies

```bash
python -m venv .venv
```

**Windows PowerShell**
```powershell
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux**
```bash
source .venv/bin/activate
```

```bash
pip install -r backend/requirements.txt
```

### 3. Start the API

Run this command from the repository root:

```bash
python -m uvicorn backend.app.main:app --reload --port 8000
```

API root: `http://127.0.0.1:8000/`  
Interactive API docs: `http://127.0.0.1:8000/docs`

### 4. Start the frontend

Open a **second terminal**:

```bash
cd frontend
python -m http.server 5500
```

Then open:

| Page | URL |
|---|---|
| Student portal | `http://127.0.0.1:5500/` |
| Admin dashboard | `http://127.0.0.1:5500/admin.html` |

Use a modern browser with Web Speech API support and grant microphone permission to test voice input. Text interaction is the fallback when speech recognition is unavailable.

## API overview

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/` | API health/root response |
| `POST` | `/conversation/message` | Continue a conversation |
| `POST` | `/complaints/` | Create a complaint |
| `GET` | `/complaints/` | List complaints; supports filters |
| `GET` | `/complaints/{complaint_id}` | Retrieve a complaint by tracking ID |
| `PUT` | `/complaints/{complaint_id}?status=...` | Update complaint status |

For exact request and response schemas, run the API and open `/docs`.

## Data model

The `complaints` table stores:

| Field | Meaning |
|---|---|
| `id` | Internal database primary key |
| `complaint_id` | Public tracking ID (`CV-####`) |
| `category` | Issue category |
| `description` | Student's issue description |
| `building`, `room` | Reported location |
| `duration` | Student-reported issue duration |
| `status` | `pending`, `in_progress`, or `resolved` |
| `created_at` | Submission timestamp |
| `confirmation_record` | Optional confirmation data |

A separate `complaint_id_sequence` table stores the next tracking number. The complaint ID also has a database uniqueness constraint.

## Project structure

```text
Campus_Voice/
├── backend/
│   ├── app/
│   │   ├── main.py             # FastAPI application and startup migrations
│   │   ├── routes.py           # Complaint and conversation API routes
│   │   ├── models.py           # SQLAlchemy models
│   │   ├── schemas.py          # Pydantic schemas
│   │   ├── database.py         # Database configuration
│   │   └── conversation.py     # Rule-based conversation manager
│   ├── init_db.py
│   └── requirements.txt
├── frontend/
│   ├── index.html              # Student interface
│   └── admin.html              # Admin dashboard
├── docs/
│   └── assets/
│       ├── campusvoice-hero.svg
│       ├── workflow.svg
│       └── architecture.svg
├── architecture.md
├── database-schema.md
└── README.md
```

## Current scope & limitations

CampusVoice is a **working prototype**, not a deployed campus-wide service.

- It is not connected to a real college maintenance department or ticketing platform.
- The conversation manager is rule-based; it is not powered by an external LLM.
- The admin interface is a prototype and does not currently provide production-grade authentication, role-based access control, or audit logging.
- SQLite is used for the prototype; production deployment would need a reviewed database and concurrency strategy.
- Speech recognition availability depends on browser support, microphone permission and device configuration.
- Real browser/microphone behavior should be verified in the target environment before presenting it as fully tested.

## Possible next steps

- Add authenticated admin roles and an audit trail.
- Integrate with an institution's actual maintenance workflow.
- Add notifications for complaint status changes.
- Improve multilingual speech handling and accessibility.
- Add automated browser end-to-end tests.
- Evaluate a production database and deployment architecture.

---

<div align="center">

### Built to make campus feedback easier to hear.

**CampusVoice** · A student-focused campus maintenance reporting prototype.

<a href="https://github.com/Sudhakar-2005/Campus_Voice">View repository</a>

</div>
