What this repo does:
CampusVoice is a functional AI-powered voice agent that allows students to report and track campus maintenance issues (broken projectors, lighting faults, water leaks, cleanliness problems) through natural spoken conversations. The system uses a rule-based conversation manager in FastAPI (Python) to guide users through gathering complaint details (category, building, room, duration), then persists the complaint to SQLite with a unique tracking ID (CV-1001, CV-1002, etc.). The frontend is static HTML with browser SpeechRecognition/Synthesis for voice input/output. This is an educational prototype, not a production system.

Load assumed: A single user or a small number of test users running through the conversation flow. Not concurrent production traffic.

---

1. **Empty field validation mismatch** (`frontend/index.html:380` + `backend/app/routes.py:28-43`)
   - **What this is:** The frontend text-input path sends empty strings for category, building, and room; the backend rejects these with HTTP 400 errors requiring non-empty values.
   - **Problem:** Even though the voice conversation flow provides values through prompts, a user invoking the text-based API directly would hit 400 errors immediately, blocking complaint submission entirely.
   - **Fix:** The frontend should send non-empty default values or the backend should accept minimal validation with guidance in the response. Minimum change: have the frontend send at least category/building/room from the conversation state when using text input.
   - **If we skip it:** Text-based API users cannot submit complaints; the voice flow works but the API surface is broken for non-voice clients.

2. **Complaint ID generation race condition** (`backend/app/routes.py:46` + `backend/app/conversation.py:322`)
   - **What this is:** Both routes and the conversation manager generate complaint IDs as `CV-{1000 + db.query(Complaint).count()}`, relying on record count for sequence numbers.
   - **Problem:** Two concurrent requests could read the same count before either commits, generating the same complaint_id. The collision check increments the sequence, but there remains a race window where both produce the same ID before the check runs.
   - **Fix:** Use database-level auto-increment or a UUID-based ID scheme instead of count-dependent generation. If count-based IDs are required, use a SELECT FOR UPDATE or sequence table to make the increment atomic.
   - **If we skip it:** Rare under single-user load but possible under concurrent access; two complaints could get the same tracking ID, breaking tracking and deduplication.

3. **CORS overly permissive** (`backend/app/main.py:64-70`)
   - **What this is:** The FastAPI app configures `allow_origins=["*"]`, allowing all origins access to all methods and headers.
   - **Problem:** In production, this allows any website to make requests to the backend, potentially exposing data or enabling cross-origin attacks. For this prototype it is acceptable, but it is a security anti-pattern.
   - **Fix:** Restrict `allow_origins` to the specific origins that need access (e.g., the frontend domain). Use a configuration-driven approach so origins can be overridden per environment.
   - **If we skip it:** Backend remains open to any origin; acceptable for local prototyping but not for deployment.

4. **Session ID not validated or regenerated** (`backend/app/main.py:168`)
   - **What this is:** New conversation sessions are created with a ConversationManager when the client-supplied session_id is not found in the in-memory store. The session_id is used as-is without validation or regeneration.
   - **Problem:** An attacker who can predict or reuse a session_id could hijack or confuse a user's conversation state. There is no session fixation protection; the server trusts the client-supplied ID blindly.
   - **Fix:** Regenerate the session_id after authentication-sensitive state transitions (e.g., after confirmation/submission), or validate that session_ids meet expected format constraints. For a prototype, at least add a note that session IDs should be unpredictable.
   - **If we skip it:** Session fixation or confusion risks if session IDs are predictable or reused across contexts.

5. **No rate limiting on complaint creation** (`backend/app/routes.py:23-77`)
   - **What this is:** The POST /complaints/ endpoint has no rate limiting, authentication, or abuse protection. Any caller can submit unlimited complaints.
   - **Problem:** Without rate limits, the endpoint is vulnerable to spam, automated abuse, or denial-of-service. A malicious actor could flood the database with complaints, inflating counts and potentially impacting performance.
   - **Fix:** Add rate limiting (e.g., per-IP or per-session) using a middleware like slowapi, or at minimum add a simple throttle based on recent request counts.
   - **If we skip it:** Spam and abuse possible; acceptable for a local demo but not for any publicly accessible deployment.

6. **SQLite concurrent write risk** (`backend/app/database.py:9-11`)
   - **What this is:** The engine is created with `connect_args={"check_same_thread": False}`, allowing the connection to be used across threads.
   - **Problem:** SQLite has well-known limitations with concurrent writes. Even with check_same_thread=False, simultaneous writes from multiple threads can cause database corruption or OperationalError: database is locked. The prototype typically runs single-threaded, but the configuration invites misuse.
   - **Fix:** For a production-grade setup, use a database engine better suited for concurrent access (PostgreSQL, MySQL with connection pooling), or add file-level locking/serialization if sticking with SQLite single-threaded.
   - **If we skip it:** Under single-threaded local development the risk is low, but the code as-written is not safe for any concurrent deployment.

7. **_get_timestamp uses local time vs model's UTC** (`backend/app/conversation.py:351-354` + `backend/app/models.py:17`)
   - **What this is:** The conversation manager's `_get_timestamp` uses `datetime.now()` (local time) while the SQLAlchemy model's `created_at` defaults to `datetime.now(timezone.utc)` (UTC). The confirmation_record stores the local-timestamp string.
   - **Problem:** Inconsistent time handling means the confirmation record's timestamp may not align with the stored created_at, causing confusion when auditing or reporting when a complaint was filed. A user in a different timezone than the server would see mismatched timestamps.
   - **Fix:** Use `datetime.now(timezone.utc)` consistently, or explicitly convert to a known timezone. The _get_timestamp function should use UTC to match the model, or the model should use local time.
   - **If we skip it:** Timestamp mismatches between the confirmation message and the database record; acceptable if no cross-timezone reporting is needed but is a correctness bug.

8. **_extract_room regex may match non-room digits** (`backend/app/conversation.py:130-138`)
   - **What this is:** The `_extract_room` method uses regex `r'room\s*(\d+)|(\d+)\s*room|(\d+)$'` to find room numbers from speech input. The code filters with `len(room_num) <= 3` to exclude non-room numbers.
   - **Problem:** The regex could match trailing digits that aren't room numbers (e.g., "The issue started since 2021" could match "2021" if it appears at the end, or "Room 101" vs "Room 3001"). The len<=3 heuristic is fragile; room numbers like "101" pass but "2024" would fail or be dropped.
   - **Fix:** Refine the regex to be more specific (e.g., require "room" prefix or limit matches to reasonable room number ranges), or add post-extraction validation against known room number formats.
   - **If we skip it:** Room numbers may be incorrectly extracted or silently dropped, leading to malformed complaints or repeated "what room?" prompts.

9. **In-memory session store doesn't persist across restarts** (`backend/app/main.py:13-18`)
   - **What this is:** The `_conversation_sessions` dictionary is pure in-memory. If the FastAPI server restarts, all session state (conversation progress, complaint info, persistence status) is lost.
   - **Problem:** Users who lose connection or are reconnected after a restart must start the conversation over. There is no session persistence mechanism (no database storage, no Redis, no file-based checkpointing). This is acknowledged in code comments but has no fallback.
   - **Fix:** Add optional session persistence to SQLite or a simple file-based cache, keyed by session_id, so that re-joining a conversation can restore prior state. For a prototype, this could be an opt-in feature.
   - **If we skip it:** Conversation state lost on server restart; users must restart the flow from the beginning.

10. **No pagination on complaint list** (`backend/app/routes.py:107-124`)
    - **What this is:** The GET /complaints/ endpoint uses `.all()` to return every complaint record in the database with no limit or offset.
    - **Problem:** As the number of complaints grows, the response size grows linearly, increasing bandwidth usage and response time. No client can efficiently retrieve individual or recent complaints without scanning the entire table.
    - **Fix:** Add `limit` and `offset` query parameters (or use a cursor-based approach) to support paginated retrieval. Even a simple `?limit=50&offset=0` pattern would suffice for a prototype.
    - **If we skip it:** List endpoint becomes progressively slower and heavier as the database grows; not a problem with 10–20 complaints but a real scaling blocker.

11. **Duplicate _get_complaint_count function** (`backend/app/conversation.py:303-311`)
    - **What this is:** ConversationManager has a `_get_complaint_count` method that queries the database count. The same count pattern appears in routes.py (for complaint ID generation) and _persist_complaint (also for ID generation).
    - **Problem:** Duplicate code across three locations increases the risk of inconsistencies (e.g., different query logic, different error handling) and makes future changes harder—any fix to the count query must be applied in three places.
    - **Fix:** Extract the count query into a shared module-level function (e.g., in database.py) or a utility that all three locations import. This reduces surface area for bugs.
    - **If we skip it:** Any future change to the complaint count logic must be applied in multiple places, increasing the chance of introducing an inconsistency.

12. **Conversation manager has no built-in timeout** (`backend/app/conversation.py` + `backend/app/main.py:16-19`)
    - **What this is:** The ConversationManager class has no concept of state timeout or inactivity expiration. The TTL mechanism (EXPIRATION_TIMEOUT=1800, RETENTION_WINDOW=300) exists only in the session store in main.py.
    - **Problem:** Inconsistent design: the conversation manager's state machine has no internal timeout, relying entirely on the API-layer session store to expire sessions. If the manager were used in a different context (different server, no session store), there would be no timeout at all. The two mechanisms drift out of sync.
    - **Fix:** Add a built-in timeout/state duration to ConversationManager, or document clearly that all timeout behavior resides in main.py and the manager is stateless regarding time. Prefer one mechanism.
    - **If we skip it:** Timeout behavior only works when the manager is used through the main.py session store; standalone use has no expiration.

13. **_now() wrapper function adds unnecessary indirection** (`backend/app/main.py:22-25`)
    - **What this is:** The `_now()` function simply returns `datetime.now(timezone.utc)` and has a docstring saying it exists "for deterministic time control in tests."
    - **Problem:** The function adds one level of indirection for a two-line operation. Tests that need to patch time currently patch `_now`, which is fine, but the wrapper itself is not complex enough to warrant a dedicated function. It could be inlined wherever used without loss of clarity.
    - **Fix:** Inline `datetime.now(timezone.utc)` wherever `_now()` is called, or keep the function if the test-patching convention is important for the project's testing patterns.
    - **If we skip it:** Minor refactor; the function works correctly but is an extra layer for no significant benefit.

14. **_print_state debug method left in production code** (`backend/app/conversation.py:356-360`)
    - **What this is:** A `_print_state` method that prints the current conversation state (category, building, room, duration) to stdout for debugging purposes.
    - **Problem:** Left in the code unconditionally; in a deployed scenario the print statements may appear in logs or interfere with output redirection. It serves no purpose in production and could potentially leak state information if logs are visible.
    - **Fix:** Wrap the method in a debug flag (e.g., `if __name__ == "__main__":`) or remove it entirely. If the project uses a logging framework, replace print with a conditional log statement.
    - **If we skip it:** Debug print statements may appear in logs; not a security bug but poor hygiene and potential information leak.

15. **API_BASE = '/' in frontend resolves to page origin** (`frontend/index.html:263`)
    - **What this is:** The frontend declares `const API_BASE = '/'`, which makes all fetch URLs relative to the page's origin. When the frontend is served on port 5500, requests go to http://127.0.0.1:5500/complaints/.
    - **Problem:** If the backend runs on a different port (e.g., 8000) or a different host, fetch requests will go to the wrong destination unless API_BASE is updated. The current setup only works for local development where frontend and backend are on the same machine; it is not portable.
    - **Fix:** Make API_BASE configurable via environment variable, or set it to the backend base URL. For production deployment, change to `API_BASE = 'http://backend-host:8000/'` or use a proxy/routing layer.
    - **If we skip it:** Frontend can only reach the backend on the same host/port; deploying to different ports or hosts breaks API connectivity.

16. **Hardcoded complaint ID range assumption** (`backend/app/routes.py:46` + `backend/app/conversation.py:322`)
    - **What this is:** Complaint ID generation uses `1000 + db.query(Complaint).count()`, assuming the sequence starts at CV-1000 and increments by 1 for each new complaint.
    - **Problem:** The code is fragile if the database is reset, data is manipulated, or the sequence is manually adjusted. If someone deletes complaints or resets the DB, the IDs may not start at 1000 as expected, or two different DB states could produce the same ID. No configuration or constant defines the starting point.
    - **Fix:** Define a constant (e.g., `COMPLAINT_ID_START = 1000`) and use it consistently, or switch to UUID-based IDs that are not dependent on database count. If count-based IDs are required, make the starting value configurable.
    - **If we skip it:** Complaint IDs may not follow the expected CV-1001, CV-1002 pattern; tracking and reporting could become confusing if IDs shift.

17. **_cleanup_sessions runs on every request** (`backend/app/main.py:33-53`)
    - **What this is:** The `_cleanup_sessions()` function iterates over all entries in `_conversation_sessions` and deletes those past the expiration + retention window. It is called at the end of every `conversation_message` request handler.
    - **Problem:** As the number of sessions grows (even if many are expired), the iteration cost grows linearly with each request. The bounded strategy prevents indefinite growth but adds O(n) overhead per request where n is the total number of sessions ever created. For a long-running server, this could become noticeable.
    - **Fix:** Run cleanup on a background periodic schedule (e.g., every few minutes via a thread or async task) instead of on every request, or use a more efficient data structure/indexed store.
    - **If we skip it:** Per-request cleanup overhead grows over time; for a short-lived demo this is negligible but not ideal for production.

18. **Confirmation record stored as JSON string in DB** (`backend/app/models.py:18`)
    - **What this is:** The `confirmation_record` column is `String` type, and the _persist_complaint method stores a formatted string like `"submitted via voice on 2026-01-15 10:30:00"`.
    - **Problem:** Storing JSON as a plain string makes it hard to query or filter on specific fields within the record (e.g., finding all complaints submitted via a certain method). SQLite has limited JSON support, and the current approach doesn't leverage it. Future changes requiring parsing of the confirmation record would need string manipulation.
    - **Fix:** Use SQLite's JSON1 extension (if available) or change the column type to store structured data, or keep it as a simple string but document that it is opaque and not queryable. For a prototype, the current approach is acceptable but should be noted as a limitation.
    - **If we skip it:** Confirmation records are opaque strings; no programmatic querying on the content is possible without custom parsing.

19. **No user feedback on API errors in frontend** (`frontend/index.html`)
    - **What this is:** The frontend JavaScript handles API responses but does not display backend error messages (400, 410, 500, etc.) to the user. A failed submission would either show a generic error or fall through without clear feedback.
    - **Problem:** Users whose complaints fail (e.g., due to missing fields, expired sessions) would not know why. The UI might show "Sending..." indefinitely or return to a default state without explanation, leading to confusion and repeated failed attempts.
    - **Fix:** Add error-state handling in the frontend to surface backend error detail to the user (e.g., show the HTTP status and detail message in a toast or inline message). Map common status codes to user-friendly messages.
    - **If we skip it:** Users are left without explanations for failed submissions; acceptable for a minimal prototype but poor UX for any production-like scenario.

20. **No validation of building/room format in conversation manager** (`backend/app/conversation.py:117-138`)
    - **What this is:** The `_extract_building` and `_extract_room` methods use simple pattern matching (substring checks, regex) to extract values from speech. There is no post-extraction validation that the values match expected formats (e.g., building must be "Block A"/"Block B"/"Block C"/"Block D", room must be a numeric string).
    - **Problem:** If a user says something that partially matches a pattern (e.g., "Block X" where X is not in the list, or a room number with letters), the extracted value could be stored in the database as-is, potentially causing downstream issues in reporting, filtering, or display. The current code would accept "Block X" and store it without complaint.
    - **Fix:** Add validation after extraction that rejects or re-prompts for values not in the expected set. For buildings, check against the known list; for rooms, verify the extracted value is purely numeric (or matches room numbering conventions).
    - **If we skip it:** Unexpected building/room values may be stored and later cause issues in display, filtering, or reporting; the voice flow currently uses known values so the risk is lower but still present.

Verdict: Healthy enough for a prototype, but must fix findings 1 (empty field validation), 6 (complaint ID race condition), and 7 (time inconsistency) before any deployment. Should fix findings 2 (session ID validation), 3 (CORS), 5 (rate limiting), and 9 (session persistence) for production readiness. Nice to have: findings 13–20 are quality-of-life improvements that do not block functionality.

Lean: -12 lines across lean findings (removing debug _print_state, inlining _now, defining ID-start constant, extracting shared count). -0 dependencies possible (no external deps removed; all fixes are internal code rearrangements).

Not checked: Frontend voice recognition/Synthesis functionality was not tested in a real browser environment; the audio pipeline (microphone capture, speech synthesis playback) was not verified. Offline/deploy edge cases (server restart during active conversation, multiple concurrent users) were not manually tested.