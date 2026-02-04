"""Conversation state management for the field sales agent."""

import json
import time
from typing import Dict, Any, Optional, List
from datetime import datetime, timedelta
from dataclasses import dataclass, asdict

from ..utils.logger import get_logger

logger = get_logger(__name__)


@dataclass
class ConversationTurn:
    """Represents a single conversation turn."""
    timestamp: datetime
    user_input: str
    agent_response: str
    intent: Optional[str] = None
    confidence: Optional[float] = None
    metadata: Optional[Dict[str, Any]] = None


@dataclass
class SessionState:
    """Represents the state of a conversation session."""
    session_id: str
    created_at: datetime
    last_activity: datetime
    turns: List[ConversationTurn]
    context: Dict[str, Any]
    user_profile: Optional[Dict[str, Any]] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "session_id": self.session_id,
            "created_at": self.created_at.isoformat(),
            "last_activity": self.last_activity.isoformat(),
            "turns": [asdict(turn) for turn in self.turns],
            "context": self.context,
            "user_profile": self.user_profile
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "SessionState":
        """Create from dictionary."""
        # Convert datetime strings back to datetime objects
        data["created_at"] = datetime.fromisoformat(data["created_at"])
        data["last_activity"] = datetime.fromisoformat(data["last_activity"])
        
        # Convert turns
        turns = []
        for turn_data in data.get("turns", []):
            turn_data["timestamp"] = datetime.fromisoformat(turn_data["timestamp"])
            turns.append(ConversationTurn(**turn_data))
        data["turns"] = turns
        
        return cls(**data)


class ConversationStateManager:
    """Manages conversation state across sessions."""
    
    def __init__(self, max_sessions: int = 1000, session_timeout: int = 3600):
        """
        Initialize conversation state manager.
        
        Args:
            max_sessions: Maximum number of sessions to keep in memory
            session_timeout: Session timeout in seconds (default: 1 hour)
        """
        self.sessions: Dict[str, SessionState] = {}
        self.max_sessions = max_sessions
        self.session_timeout = session_timeout
        self._cleanup_interval = 300  # 5 minutes
        self._last_cleanup = time.time()
    
    def create_session(self, session_id: str) -> SessionState:
        """Create a new conversation session."""
        now = datetime.utcnow()
        
        session = SessionState(
            session_id=session_id,
            created_at=now,
            last_activity=now,
            turns=[],
            context={},
            user_profile={}
        )
        
        self.sessions[session_id] = session
        logger.info(f"Created new session: {session_id}")
        
        # Cleanup old sessions if needed
        self._cleanup_if_needed()
        
        return session
    
    def get_session(self, session_id: str) -> Optional[SessionState]:
        """Get a session by ID."""
        session = self.sessions.get(session_id)
        
        if session:
            # Check if session has timed out
            if self._is_session_expired(session):
                logger.info(f"Session {session_id} expired, removing")
                del self.sessions[session_id]
                return None
            
            # Update last activity
            session.last_activity = datetime.utcnow()
        
        return session
    
    def add_turn(self, 
                session_id: str,
                user_input: str,
                agent_response: str,
                intent: Optional[str] = None,
                confidence: Optional[float] = None,
                metadata: Optional[Dict[str, Any]] = None) -> bool:
        """Add a conversation turn to a session."""
        session = self.get_session(session_id)
        
        if not session:
            session = self.create_session(session_id)
        
        turn = ConversationTurn(
            timestamp=datetime.utcnow(),
            user_input=user_input,
            agent_response=agent_response,
            intent=intent,
            confidence=confidence,
            metadata=metadata
        )
        
        session.turns.append(turn)
        
        # Update context based on the turn
        self._update_context(session, turn)
        
        logger.debug(f"Added turn to session {session_id}. Total turns: {len(session.turns)}")
        return True
    
    def get_recent_turns(self, session_id: str, limit: int = 5) -> List[ConversationTurn]:
        """Get recent conversation turns for a session."""
        session = self.get_session(session_id)
        
        if not session:
            return []
        
        return session.turns[-limit:] if session.turns else []
    
    def get_context(self, session_id: str) -> Dict[str, Any]:
        """Get the context for a session."""
        session = self.get_session(session_id)
        return session.context if session else {}
    
    def update_context(self, session_id: str, context_updates: Dict[str, Any]) -> bool:
        """Update the context for a session."""
        session = self.get_session(session_id)
        
        if not session:
            return False
        
        session.context.update(context_updates)
        return True
    
    def get_user_profile(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Get the user profile for a session."""
        session = self.get_session(session_id)
        return session.user_profile if session else None
    
    def update_user_profile(self, session_id: str, profile_updates: Dict[str, Any]) -> bool:
        """Update the user profile for a session."""
        session = self.get_session(session_id)
        
        if not session:
            return False
        
        if not session.user_profile:
            session.user_profile = {}
        
        session.user_profile.update(profile_updates)
        return True
    
    def delete_session(self, session_id: str) -> bool:
        """Delete a session."""
        if session_id in self.sessions:
            del self.sessions[session_id]
            logger.info(f"Deleted session: {session_id}")
            return True
        return False
    
    def get_session_stats(self) -> Dict[str, Any]:
        """Get statistics about active sessions."""
        now = time.time()
        
        # Count active sessions (non-expired)
        active_count = sum(1 for session in self.sessions.values() 
                          if not self._is_session_expired(session))
        
        # Count total turns
        total_turns = sum(len(session.turns) for session in self.sessions.values())
        
        # Get oldest and newest sessions
        if self.sessions:
            oldest_session = min(self.sessions.values(), key=lambda s: s.created_at)
            newest_session = max(self.sessions.values(), key=lambda s: s.created_at)
        else:
            oldest_session = newest_session = None
        
        return {
            "total_sessions": len(self.sessions),
            "active_sessions": active_count,
            "total_turns": total_turns,
            "oldest_session": oldest_session.session_id if oldest_session else None,
            "newest_session": newest_session.session_id if newest_session else None,
            "session_timeout": self.session_timeout
        }
    
    def _update_context(self, session: SessionState, turn: ConversationTurn):
        """Update session context based on conversation turn."""
        # Extract entities from user input
        if turn.intent:
            session.context["last_intent"] = turn.intent
            session.context["intent_history"] = session.context.get("intent_history", [])
            session.context["intent_history"].append({
                "intent": turn.intent,
                "timestamp": turn.timestamp.isoformat()
            })
        
        # Extract company names (simple pattern matching)
        user_input_lower = turn.user_input.lower()
        if any(keyword in user_input_lower for keyword in ["prepare", "meeting", "prep"]):
            # Try to extract company name
            for word in turn.user_input.split():
                if word[0].isupper() and len(word) > 3:
                    session.context["last_company_mentioned"] = word
                    break
        
        # Update conversation metrics
        session.context["total_turns"] = len(session.turns)
        session.context["last_turn_time"] = turn.timestamp.isoformat()
    
    def _is_session_expired(self, session: SessionState) -> bool:
        """Check if a session has expired."""
        time_diff = datetime.utcnow() - session.last_activity
        return time_diff.total_seconds() > self.session_timeout
    
    def _cleanup_if_needed(self):
        """Cleanup expired sessions if needed."""
        now = time.time()
        
        # Check if it's time for cleanup
        if now - self._last_cleanup < self._cleanup_interval:
            return
        
        # Find expired sessions
        expired_sessions = [
            session_id for session_id, session in self.sessions.items()
            if self._is_session_expired(session)
        ]
        
        # Remove expired sessions
        for session_id in expired_sessions:
            del self.sessions[session_id]
        
        # If still too many sessions, remove oldest ones
        if len(self.sessions) > self.max_sessions:
            # Sort by last activity and remove oldest
            sorted_sessions = sorted(
                self.sessions.items(),
                key=lambda x: x[1].last_activity
            )
            
            sessions_to_remove = len(self.sessions) - self.max_sessions
            for session_id, _ in sorted_sessions[:sessions_to_remove]:
                del self.sessions[session_id]
        
        self._last_cleanup = now
        
        if expired_sessions:
            logger.info(f"Cleaned up {len(expired_sessions)} expired sessions")


# Global conversation state manager instance
conversation_manager = ConversationStateManager()
