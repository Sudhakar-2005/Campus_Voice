import os
os.chdir('D:\\\\AI-Learning\\\\CampusVoice')

# Read the admin.html duration display section
with open('frontend/admin.html', 'r') as f:
    content = f.read()

# Find the duration display section in loadAllComplaints
# Let's search for the relevant parts
import re

# Find the complaints.forEach section
match = re.search(r'complaints\.forEach\(c \{\n([^}]+)\n\}', content)
if match:
    section = match.group(1)
    print("=== complaints.forEach section ===")
    print(section[:2000])

print()

# Search for duration display logic
match2 = re.search(r'durationDisplay[^;]*;', content)
if match2:
    print(f"durationDisplay found: {match2.group()[:200]}")

# Check for the duration display logic
match3 = re.search(r'if \(c\.duration && c\.duration\.trim\(\)\)', content)
if match3:
    print(f"\nOriginal duration check found")

match4 = re.search(r'Not provided', content)
if match4:
    print(f"'Not provided' found in file")

# CalculateDuration function
match5 = re.search(r'function calculateDuration[^}]*}', content)
if match5:
    print(f"\ncalculateDuration function:")
    print(match5.group()[:500])