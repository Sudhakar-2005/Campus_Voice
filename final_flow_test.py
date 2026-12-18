import sys
sys.path.insert(0, 'backend')
from fastapi.testclient import TestClient
from backend.app.main import app
client = TestClient(app)

# Full conversation flow test with improved intent recognition
test_messages = [
    ("I want to report a maintenance issue", ["Block B", "Room 204", "Since yesterday", "yes"]),
    ("The projector isn't working", ["Block B", "Room 204", "Since yesterday", "yes"]),
    ("Hi", None),  # Should stay in greeting
    ("There is a water leak", ["Block B", "Room 204", "Since yesterday", "yes"]),
]

for msg, continuation in test_messages:
    session_id = 'final-' + msg[:15].replace(' ', '-').replace("'", '')
    
    r = client.post('/conversation/message', json={'session_id': session_id, 'message': msg})
    d = r.json()
    state = d['state']
    cid = d.get('complaint_id')
    
    print(f'Message: "{msg}"')
    print(f'  First state: {state}, complaint_id: {cid}')
    
    if continuation and state not in ('completed', 'confirming_submission'):
        for cmsg in continuation:
            r = client.post('/conversation/message', json={'session_id': session_id, 'message': cmsg})
            d = r.json()
            state = d['state']
            cid = d.get('complaint_id')
            print(f'  After "{cmsg}": state={state}, complaint_id={cid}')
    
    if state == 'completed':
        print(f'  -> Conversation completed with tracking ID: {cid}')
    print()

print('All flow tests completed!')
