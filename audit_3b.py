import os
os.chdir('D:\\\\AI-Learning\\\\CampusVoice')

with open('frontend/admin.html', 'r') as f:
    content = f.read()

# Find the exact duration display code in loadAllComplaints
# Let's search more specifically
import re

# Find the line with "Duration" in the context of the table
lines = content.split('\n')
for i, line in enumerate(lines):
    if 'duration' in line.lower() and 'c.' in line:
        # Print context
        start = max(0, i-2)
        end = min(len(lines), i+3)
        for j in range(start, end):
            marker = ">>>" if j == i else "   "
            print(f"{marker} {j+1}: {lines[j]}")
        print()

# Also find the duration display logic
for i, line in enumerate(lines):
    if 'durationDisplay' in line:
        start = max(0, i-1)
        end = min(len(lines), i+2)
        for j in range(start, end):
            marker = ">>>" if j == i else "   "
            print(f"{marker} {j+1}: {lines[j]}")
        print()