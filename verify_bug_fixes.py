#!/usr/bin/env python
"""Verify both bug fixes."""
import sys
sys.path.insert(0, 'backend')

from fastapi.testclient import TestClient
from backend.app.main import app
client = TestClient(app)

# Bug 1 test: Capture description from initial complaint
print('=== Bug 1: Description capture ===')
session_id = 'bug1-test'
messages = [
    'I want to report a maintenance issue',
    'The projector in my classroom is not working',
    'Block A',
    'Room 56',
    "Since yesterday. We couldn't use the projector during today's lecture.",
    'yes'
]
for msg in messages:
    r = client.post('/conversation/message', json={'session_id': session_id, 'message': msg})
    d = r.json()
    print(f'  "{msg}" -> state={d["state"]}, complaint_id={d.get("complaint_id")}, is_complete={d.get("is_complete")}')

# Check the final complaint from DB
from backend.app.database import SessionLocal, engine
from backend.app.models import Complaint
db = SessionLocal()
complaints = db.query(Complaint).all()
db.close()
print(f'  DB complaints count: {len(complaints)}')
for c in complaints:
    print(f'  - {c.complaint_id}: category={c.category}, description={c.description}, building={c.building}, room={c.room}')

# Bug 2 test: New complaint after completion
print()
print('=== Bug 2: New complaint after completion ===')
session_id2 = 'bug2-test'
# First complaint
r = client.post('/conversation/message', json={'session_id': session_id2, 'message': "Our classroom projector isn't working"})
d = r.json()
print(f'  First complaint: state={d["state"]}, complaint_id={d.get("complaint_id")}')

# Continue to completion
continuation = ['Block B', 'Room 204', 'Since yesterday', 'yes']
for cmsg in continuation:
    r = client.post('/conversation/message', json={'session_id': session_id2, 'message': cmsg})
    d = r.json()
    print(f'  After "{cmsg}": state={d["state"]}, complaint_id={d.get("complaint_id")}')

# Now try to start a new complaint
r = client.post('/conversation/message', json={'session_id': session_id2, 'message': 'I have another complaint'})
d = r.json()
print(f'  After "I have another complaint": state={d["state"]}, complaint_id={d.get("complaint_id")}, response={d["response"][:80]}')

# Submit the new complaint
r = client.post('/conversation/message', json={'session_id': session_id2, 'message': 'Water leakage problem'})
d = r.json()
print(f'  After "Water leakage problem": state={d["state"]}, complaint_id={d.get("complaint_id")}')

# Continue new complaint
continuation2 = ['Block C', 'Room 101', 'Since two days', 'yes']
for cmsg in continuation2:
    r = client.post('/conversation/message', json={'session_id': session_id2, 'message': cmsg})
    d = r.json()
    print(f'  After "{cmsg}": state={d["state"]}, complaint_id={d.get("complaint_id")}')

# Check DB has exactly 2 complaints
db = SessionLocal()
complaints = db.query(Complaint).all()
db.close()
print(f'  DB total complaints: {len(complaints)}')
for c in complaints:
    print(f'  - {c.complaint_id}: category={c.category}, description={c.description}')

print()
print('Verification complete.')