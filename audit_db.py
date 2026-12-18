import os
os.chdir('D:\\\\AI-Learning\\\\CampusVoice')

import sqlite3

conn = sqlite3.connect('campusvoice.db')
cursor = conn.cursor()

# Check total count
cursor.execute('SELECT COUNT(*) FROM complaints')
count = cursor.fetchone()[0]
print(f'Total complaints: {count}')

# Check all tracking IDs
cursor.execute('SELECT complaint_id FROM complaints ORDER BY id')
ids = cursor.fetchall()
print(f'IDs: {[row[0] for row in ids]}')

# Status distribution
cursor.execute('SELECT status, COUNT(*) FROM complaints GROUP BY status')
dist = cursor.fetchall()
print(f'Status distribution: {dist}')

# Check original 4 records
cursor.execute('SELECT complaint_id, category, description, building, room, duration, status FROM complaints WHERE complaint_id IN ("CV-1000","CV-1001","CV-1002","CV-1003") ORDER BY id')
original = cursor.fetchall()
print(f'Original 4 records:')
for row in original:
    print(f'  {row}')

conn.close()