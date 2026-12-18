"""Rule-based conversation manager for CampusVoice.

Handles intent recognition, information extraction, follow-up questions,
and conversation state management without an external LLM provider.
"""

from enum import Enum
from typing import Optional, Dict, Any
import re


class ConversationState(Enum):
    """Possible states of the conversation."""
    GREETING = "greeting"
    ASKING_BUILDING = "asking_building"
    ASKING_ROOM = "asking_room"
    ASKING_DURATION = "asking_duration"
    CONFIRMING_SUBMISSION = "confirming_submission"
    COMPLETED = "completed"


class ComplaintInfo:
    """Structured complaint information extracted from conversation."""

    def __init__(self):
        self.category: Optional[str] = None
        self.description: Optional[str] = None
        self.building: Optional[str] = None
        self.room: Optional[str] = None
        self.duration: Optional[str] = None


class ConversationManager:
    """Manages the conversational flow for complaint reporting."""

    def __init__(self):
        self.state = ConversationState.GREETING
        self.info = ComplaintInfo()
        self.last_recognized_speech: Optional[str] = None
        self.persisted_complaint_id: Optional[str] = None

    def process_speech(self, speech: str) -> Dict[str, Any]:
        """Process recognized speech and return agent response.

        Returns a dict with:
        - 'response': The agent's spoken response
        - 'state': The new conversation state
        - 'info_updated': Boolean indicating if info was updated
        """
        self.last_recognized_speech = speech

        # If conversation just completed, check if user wants a new complaint.
        # If so, reset the manager state to allow a fresh flow; otherwise
        # keep returning the completed response (duplicate-confirmation guard).
        if self.state == ConversationState.COMPLETED:
            speech_lower = speech.lower().strip()
            new_complaint_keywords = ['another complaint', 'new complaint', 'I have another', 'report another']
            if any(kw in speech_lower for kw in new_complaint_keywords):
                # Reset conversation for a new complaint
                self.state = ConversationState.GREETING
                self.info = ComplaintInfo()
                self.persisted_complaint_id = None
                self.last_recognized_speech = None
                # Fall through to handle as a new greeting flow
            else:
                # Not a new-complaint request — return the completed guard response
                result = {
                    "response": (
                        f"Your complaint has already been registered. "
                        f"Your tracking ID is {self.persisted_complaint_id}."
                    ),
                    "state": ConversationState.COMPLETED,
                    "info_updated": False,
                }
                return result

        result = {
            "response": "",
            "state": self.state,
            "info_updated": False,
        }

        # Normalize speech for matching
        speech_lower = speech.lower().strip()

        # Handle based on current conversation state
        if self.state == ConversationState.GREETING:
            result = self._handle_greeting(speech_lower)
        elif self.state == ConversationState.ASKING_BUILDING:
            result = self._handle_building(speech_lower)
        elif self.state == ConversationState.ASKING_ROOM:
            result = self._handle_room(speech_lower)
        elif self.state == ConversationState.ASKING_DURATION:
            result = self._handle_duration(speech_lower)
        elif self.state == ConversationState.CONFIRMING_SUBMISSION:
            result = self._handle_confirmation(speech_lower)

        # Update conversation state
        self.state = result["state"]
        if result["info_updated"]:
            self._print_state()

        return result

    def _is_complaint_intent(self, speech_lower: str) -> bool:
        """Check if speech indicates intent to report a complaint."""
        # Expand common contractions
        expanded = speech_lower.replace("n't", " not")
        expanded = expanded.replace("'re", " are")
        expanded = expanded.replace("'s", " is")
        expanded = expanded.replace("'d", " would")
        expanded = expanded.replace("'ll", " will")
        
        # Patterns that indicate a complaint intent
        complaint_patterns = [
            "not working", "broken", "stopped working",
            "report a", "reporting a", "file a complaint",
            "complaint about", "issue with", "problem with",
            "leak", "cleaning", "dirty",
            "have another", "another complaint",
            "want to report",
        ]
        return any(pattern in expanded for pattern in complaint_patterns)

    def _extract_category(self, speech_lower: str) -> Optional[str]:
        """Extract complaint category from speech."""
        category_map = {
            'projector': 'Projector',
            'projectors': 'Projector',
            'screen': 'Projector',
            'screens': 'Projector',
            'light': 'Lighting',
            'lights': 'Lighting',
            'lighting': 'Lighting',
            'water': 'Water',
            'leak': 'Water',
            'clean': 'Cleanliness',
            'cleanliness': 'Cleanliness',
        }
        for key, category in category_map.items():
            if key in speech_lower:
                return category
        return None

    def _extract_building(self, speech_lower: str) -> Optional[str]:
        """Extract building/block from speech."""
        building_patterns = [
            ('block a', 'Block A'),
            ('block b', 'Block B'),
            ('block c', 'Block C'),
            ('block d', 'Block D'),
        ]
        for pattern, building in building_patterns:
            if pattern in speech_lower:
                return building
        return None

    def _extract_room(self, speech: str) -> Optional[str]:
        """Extract room number from speech."""
        room_match = re.search(r'room\s*(\d+)|(\d+)\s*room|(\d+)$', speech, re.IGNORECASE)
        if room_match:
            room_num = room_match.group(1) or room_match.group(2) or room_match.group(3)
            # Filter out non-room numbers (e.g., "since 2024")
            if room_num and len(room_num) <= 3:
                return room_num
        return None

    def _handle_greeting(self, speech_lower: str) -> Dict[str, Any]:
        """Handle initial greeting and intent detection."""
        result = {"response": "", "state": ConversationState.GREETING, "info_updated": False}

        if self._is_complaint_intent(speech_lower):
            # Student wants to report a complaint
            self.info.category = self._extract_category(speech_lower)
            # Capture the complaint description only when a known category is found.
            # This avoids capturing the greeting text ("I want to report a maintenance issue")
            # as the description; the description comes from the actual complaint speech.
            if self.info.category is not None and self.info.description is None:
                self.info.description = speech_lower
            building = self._extract_building(speech_lower)

            if building:
                # Student provided building in initial speech
                self.info.building = building
                result["response"] = (
                    f"Thank you. Which room number should I note? "
                    f"(e.g., Room 204)"
                )
                result["state"] = ConversationState.ASKING_ROOM
            else:
                # Need to ask for building first
                result["response"] = (
                    "I'd help you report a maintenance issue. "
                    "Which building and classroom are you in?"
                )
                result["state"] = ConversationState.ASKING_BUILDING
        else:
            result["response"] = (
                "I'm CampusVoice, your campus maintenance assistant. "
                "I can help you report issues with projectors, lighting, water, or cleanliness. "
                "Would you like to report a problem?"
            )
            # Stay in GREETING state - offer again

        return result

    def _handle_building(self, speech_lower: str) -> Dict[str, Any]:
        """Handle building extraction and transition to room question."""
        result = {"response": "", "state": ConversationState.ASKING_BUILDING, "info_updated": False}

        building = self._extract_building(speech_lower)
        if building:
            self.info.building = building
            result["info_updated"] = True

        # If complaint intent is detected and category/description still missing,
        # capture them from the current speech (e.g. the initial complaint text
        # that was processed when the conversation entered this state).
        if self.info.category is None and self._is_complaint_intent(speech_lower):
            self.info.category = self._extract_category(speech_lower)
            if self.info.category is not None and self.info.description is None:
                self.info.description = speech_lower

        if self.info.building:
            result["response"] = (
                f"Thank you. Which room number should I note? "
                f"(e.g., Room 204)"
            )
            result["state"] = ConversationState.ASKING_ROOM
        else:
            # Didn't recognize building, ask again
            result["response"] = (
                "Which building and classroom are you in? "
                "For example: Block B, Room 204"
            )
            # Stay in ASKING_BUILDING state

        return result

    def _handle_room(self, speech: str) -> Dict[str, Any]:
        """Handle room extraction and transition to duration question."""
        result = {"response": "", "state": ConversationState.ASKING_ROOM, "info_updated": False}

        room = self._extract_room(speech)
        if room:
            self.info.room = room
            result["info_updated"] = True

        if self.info.room:
            result["response"] = (
                f"Got it - Room {self.info.room}. "
                "How long has this been happening? "
                "Since yesterday, or perhaps a different time?"
            )
            result["state"] = ConversationState.ASKING_DURATION
        else:
            result["response"] = (
                "What room number are you in? "
                "For example: Room 204"
            )
            # Stay in ASKING_ROOM state

        return result

    def _handle_duration(self, speech_lower: str) -> Dict[str, Any]:
        """Handle duration extraction and present summary."""
        result = {"response": "", "state": ConversationState.ASKING_DURATION, "info_updated": False}

        # Extract duration
        if 'yesterday' in speech_lower:
            self.info.duration = 'Since yesterday'
        elif 'today' in speech_lower:
            self.info.duration = 'Since today'
        else:
            # Try to extract time pattern
            time_match = re.search(r'(\d+)\s*(hour|minute|min)', speech_lower)
            if time_match:
                self.info.duration = f"{time_match.group(1)} {time_match.group(2)}(s) ago"
            else:
                # Store the raw duration text
                self.info.duration = speech_lower

        if self.info.duration:
            # Present summary for confirmation
            category = self.info.category or 'unspecified category'
            building = self.info.building or 'unknown building'
            room = self.info.room or 'unknown room'

            summary = (
                f"Let me confirm the complaint details:\n"
                f"- Category: {category}\n"
                f"- Location: {building}, {room}\n"
                f"- Duration: {self.info.duration}\n"
                f"- Description: {self.info.description or 'Not specified'}\n\n"
                f"Shall I submit this complaint?"
            )
            result["response"] = summary
            result["state"] = ConversationState.CONFIRMING_SUBMISSION
        else:
            result["response"] = (
                "How long has the issue been happening? "
                "For example: 'Since yesterday' or 'For about an hour'"
            )
            # Stay in ASKING_DURATION state

        return result

    def _handle_confirmation(self, speech_lower: str) -> Dict[str, Any]:
        """Handle submission confirmation."""
        result = {"response": "", "state": ConversationState.CONFIRMING_SUBMISSION, "info_updated": False}

        # Prevent duplicate persistence: if already persisted, return original tracking ID
        if self.persisted_complaint_id is not None:
            result["response"] = (
                f"Your complaint has already been registered. "
                f"Your tracking ID is {self.persisted_complaint_id}."
            )
            result["state"] = ConversationState.COMPLETED
            return result

        if any(kw in speech_lower for kw in ['yes', 'submit', 'send', 'confirm']):
            # Submit the complaint
            persisted_id = self._persist_complaint()
            self.persisted_complaint_id = persisted_id
            result["response"] = (
                f"Your complaint has been registered. "
                f"Your tracking ID is {persisted_id}. "
                f"You can track your complaint status using this ID."
            )
            result["state"] = ConversationState.COMPLETED
        elif any(kw in speech_lower for kw in ['no', 'cancel', 'change']):
            result["response"] = "No problem. If you need to report another issue later, just let me know!"
            result["state"] = ConversationState.GREETING
            # Reset persisted ID if user cancels/changes
            self.persisted_complaint_id = None
        else:
            result["response"] = (
                "I didn't catch that. Would you like me to submit the complaint "
                "with the details above, or would you like to make changes?"
            )

        return result

    def _get_complaint_count(self) -> int:
        """Get the number of complaints in the database."""
        from .models import Complaint
        from .database import SessionLocal

        db = SessionLocal()
        count = db.query(Complaint).count()
        db.close()
        return count

    def _persist_complaint(self):
        """Persist the complaint to the database."""
        from .models import Complaint
        from .database import engine, SessionLocal
        from sqlalchemy import select

        db = SessionLocal()
        try:
            # Generate unique complaint ID
            complaint_id = f"CV-{1000 + db.query(Complaint).count()}"

            # Check for collision
            existing = db.scalar(
                select(Complaint).where(Complaint.complaint_id == complaint_id)
            )
            if existing:
                complaint_id = f"CV-{1001 + db.query(Complaint).count()}"

            complaint = Complaint(
                complaint_id=complaint_id,
                category=self.info.category or 'Unknown',
                description=self.info.description or 'No description provided',
                building=self.info.building or 'Unknown',
                room=self.info.room or 'Unknown',
                status='pending',
                duration=self.info.duration,
                confirmation_record=f"submitted via voice on {self._get_timestamp()}",
            )

            db.add(complaint)
            db.commit()
        except Exception:
            db.rollback()
            raise
        finally:
            db.close()

        return complaint_id

    def _get_timestamp(self) -> str:
        """Get current timestamp string."""
        from datetime import datetime
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def _print_state(self):
        """Print current conversation state for debugging."""
        print(f"State: {self.state}, Info: category={self.info.category}, "
              f"building={self.info.building}, room={self.info.room}, "
              f"duration={self.info.duration}")


# For testing
if __name__ == '__main__':
    manager = ConversationManager()

    test_conversations = [
        "Our classroom projector isn't working",
        "Block B",
        "Room 204",
        "Since yesterday",
        "yes"
    ]

    print("=== Testing Conversation Manager ===\n")
    for speech in test_conversations:
        result = manager.process_speech(speech)
        print(f"Student: \"{speech}\"")
        print(f"Agent: {result['response']}")
        print(f"State: {result['state']}")
        print()