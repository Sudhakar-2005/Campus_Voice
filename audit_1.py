import os
os.chdir('D:\\\\AI-Learning\\\\CampusVoice')

import sqlite3

conn = sqlite3.connect('campusvoice.db')
cursor = conn.cursor()

# Total count
cursor.execute('SELECT COUNT(*) FROM complaints')
count = cursor.fetchone()[0]
print(f'Total complaint count: {count}')

# All complaint IDs
cursor.execute('SELECT complaint_id FROM complaints ORDER BY id')
ids = cursor.fetchall()
print(f'Complaint IDs: {[row[0] for row in ids]}')

# Status distribution
cursor.execute('SELECT status, COUNT(*) FROM complaints GROUP BY status')
status_dist = cursor.fetchall()
print(f'Status distribution: {status_dist}')

# Duration column check
cursor.execute('PRAGMA table_info(complaints)')
cols = cursor.fetchall()
print(f'Table columns: {[(c[1], c[2]) for c in cols]}')
has_duration = any(c[1] == 'duration' for c in cols)
print(f'Has duration column: {has_duration}')

# Check original 4 records
cursor.execute('SELECT complaint_id, category, building, room, status, duration FROM complaints WHERE complaint_id IN ("CV-1000","CV-1001","CV-1002","CV-1003") ORDER BY id')
original = cursor.fetchall()
print(f'Original 4 records details:')
for row in original:
    print(f'  {row}')

conn.close()