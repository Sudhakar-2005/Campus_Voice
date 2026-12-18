import os
os.chdir('D:\\\\AI-Learning\\\\CampusVoice')

import sqlite3
from fastapi.testclient import TestClient
from backend.app.main import app

# First, inspect the tracking ID generation from the code
print("=== Tracking ID Generation Code Inspection ===")
with open('backend/app/routes.py', 'r') as f:
    routes_code = f.read()

# Find the ID generation logic
import re
# Look for complaint_id generation
match = re.search(r'complaint_id = f"CV-(\d+ +count)', routes_code)
if match:
    print(f'Found complaint_id generation pattern')

# Show the create_complaint function's ID generation
match2 = re.search(r'count = db\.query\(models\.Complaint\)\.count\(\)\n\s+complaint_id = f"CV-(\d+ +count)', routes_code)
if match2:
    print(f'Count-based ID generation found')

# Show exact lines
lines = routes_code.split('\n')
for i, line in enumerate(lines):
    if 'complaint_id' in line and 'CV-' in line:
        print(f'Line {i+1}: {line}')

print()

# Now inspect database
conn = sqlite3.connect('campusvoice.db')
cursor = conn.cursor()

# Check for CV-1004 through CV-1044 or similar
cursor.execute('SELECT complaint_id FROM complaints WHERE complaint_id LIKE "CV-100%" ORDER BY complaint_id LIMIT 20')
ids_100 = cursor.fetchall()
print(f'Complaints starting CV-1000: {ids_100}')

# Get the full list of IDs
cursor.execute('SELECT complaint_id FROM complaints ORDER BY id')
all_ids = cursor.fetchall()
print(f'All complaint IDs count: {len(all_ids)}')
print(f'Last few IDs: {[row[0] for row in all_ids[-5:]]}')

conn.close()

print()
print("=== Test creating new complaint ===")
client = TestClient(app)
resp = client.post('/complaints/', json={
    'category': 'Test',
    'description': 'Test',
    'building': 'Block X',
    'room': '101'
})
print(f'New complaint ID: {resp.json().get("complaint_id")}')