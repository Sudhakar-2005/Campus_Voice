import os
os.chdir('D:\\AI-Learning\\CampusVoice')

from fastapi.testclient import TestClient
from backend.app.main import app
client = TestClient(app)

# Test GET /complaints/
print('=== GET /complaints/ ===')
resp = client.get('/complaints/')
data = resp.json()
print(f'Status: {resp.status_code}')
print(f'Number of complaints: {len(data)}')
if data:
    c = data[0]
    keys = list(c.keys())
    print(f'First complaint keys: {keys}')
    desc = 'description' in c
    build = 'building' in c
    room = 'room' in c
    dur = 'duration' in c
    print(f'Has description: {desc}')
    print(f'Has building: {build}')
    print(f'Has room: {room}')
    print(f'Has duration: {dur}')
    print(f'Sample data: {c}')

print()
print('=== GET /complaints/CV-1000 ===')
resp2 = client.get('/complaints/CV-1000')
data2 = resp2.json()
print(f'Status: {resp2.status_code}')
print(f'Keys: {list(data2.keys())}')
print(f'Full data: {data2}')

print()
print('=== PUT /complaints/CV-1000?status=in_progress ===')
resp3 = client.put('/complaints/CV-1000?status=in_progress')
data3 = resp3.json()
print(f'Status: {resp3.status_code}')
print(f'Updated status: {data3.get("status")}')

print()
print('=== Database records ===')
import sqlite3
conn = sqlite3.connect('backend/campusvoice.db')
cursor = conn.cursor()
cursor.execute('SELECT * FROM complaints')
rows = cursor.fetchall()
print(f'Total records in DB: {len(rows)}')
for row in rows:
    print(f'  {row}')
conn.close()
