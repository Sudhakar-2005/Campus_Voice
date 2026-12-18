import os
os.chdir('D:\\\\AI-Learning\\\\CampusVoice')

# First, verify the database has the duration column
import sqlite3
conn = sqlite3.connect('backend/campusvoice.db')
cursor = conn.cursor()
cursor.execute("PRAGMA table_info(complaints)")
cols = cursor.fetchall()
print('Database columns:')
has_duration = False
for col in cols:
    print(f'  {col[1]}: {col[2]}')
    if col[1] == 'duration':
        has_duration = True
print(f'Has duration column: {has_duration}')
conn.close()

from fastapi.testclient import TestClient
from backend.app.main import app
import backend.app.models as m
from backend.app.database import engine, Base
from sqlalchemy import inspect

# Refresh SQLAlchemy metadata
Base.metadata.reflect(bind=engine)
inspector = inspect(engine)
cols_after = inspector.get_columns('complaints')
print(f'\nSQLAlchemy columns after reflect:')
has_dur_after = False
for c in cols_after:
    print(f'  {c["name"]}: {c["type"]}')
    if c["name"] == 'duration':
        has_dur_after = True
print(f'Has duration after reflect: {has_dur_after}')

client = TestClient(app)

print('\n=== Testing complaint creation ===')
# Test creating a complaint with duration in the payload
resp = client.post('/complaints/', json={
    'category': 'Projector',
    'description': 'Projector not working',
    'building': 'Block A',
    'room': '204'
})
print(f'Create status: {resp.status_code}')
if resp.status_code == 201:
    data = resp.json()
    print(f'Complaint ID: {data.get("complaint_id")}')
    print(f'Duration in response: {data.get("duration")}')
    print(f'Other fields: category={data.get("category")}, building={data.get("building")}, room={data.get("room")}')
else:
    print(f'Error: {resp.json()}')

print('\n=== Testing list endpoint ===')
resp2 = client.get('/complaints/')
print(f'List status: {resp2.status_code}')
if resp2.status_code == 200:
    list_data = resp2.json()
    print(f'Number of complaints: {len(list_data)}')
    if list_data:
        c = list_data[0]
        keys = list(c.keys())
        print(f'List item keys: {keys}')
        print(f'Has duration: {"duration" in keys}')
        if "duration" in keys:
            print(f'Duration value: {c["duration"]}')

print('\n=== Testing detail endpoint ===')
first_id = list_data[0].get('complaint_id') if list_data else None
if first_id:
    resp3 = client.get(f'/complaints/{first_id}')
    print(f'Detail status: {resp3.status_code}')
    if resp3.status_code == 200:
        detail_data = resp3.json()
        print(f'Detail has duration: {"duration" in detail_data}')
        print(f'Detail duration value: {detail_data.get("duration")}')
        print(f'Detail keys: {list(detail_data.keys())}')

print('\n=== Testing status update ===')
if first_id:
    resp5 = client.put('/complaints/' + first_id + '?status=in_progress')
    print(f'Update status: {resp5.status_code}')
    if resp5.status_code == 200:
        updated = resp5.json()
        print(f'Updated status: {updated.get("status")}')

# Verify existing records still have their data
print('\n=== Verifying existing 4 records ===')
conn = sqlite3.connect('backend/campusvoice.db')
cursor = conn.cursor()
cursor.execute('SELECT complaint_id, status, duration FROM complaints ORDER BY id')
rows = cursor.fetchall()
print(f'4 records - complaint_id, status, duration:')
for row in rows:
    print(f'  {row}')
conn.close()

print('\n=== All tests done! ===')