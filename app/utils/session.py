"""
Session Management
Tracks user sessions and conversation state
"""
from typing import Dict, Any, Optional
from datetime import datetime, timedelta
from app.core.logger import logger

class SessionManager:
    def __init__(self):
        # In-memory session storage (use Redis/DB for production)
        self.sessions: Dict[str, Dict[str, Any]] = {}
        self.session_timeout = timedelta(hours=24)  # 24-hour session timeout
    
    def create_session(self, phone_number: str, user_name: str = None) -> Dict[str, Any]:
        """
        Create a new session for a user
        """
        session_data = {
            "phone_number": phone_number,
            "user_name": user_name or "there",
            "created_at": datetime.now(),
            "last_activity": datetime.now(),
            "state": "active",
            "conversation_history": [],
            "current_menu_state": "MAIN",
            "menu_stack": ["MAIN"],  # Stack for back navigation
            "user_preferences": {}
        }
        
        self.sessions[phone_number] = session_data
        logger.info(f"Created new session for {phone_number} (name: {user_name})")
        return session_data
    
    def get_session(self, phone_number: str) -> Optional[Dict[str, Any]]:
        """
        Get session data for a user
        """
        session = self.sessions.get(phone_number)
        
        if session:
            # Check if session has expired
            if self._is_session_expired(session):
                self.end_session(phone_number)
                return None
            
            # Update last activity
            session["last_activity"] = datetime.now()
        
        return session
    
    def has_session(self, phone_number: str) -> bool:
        """
        Check if user has an active session
        """
        return self.get_session(phone_number) is not None
    
    def update_session(self, phone_number: str, updates: Dict[str, Any]) -> bool:
        """
        Update session data
        """
        session = self.get_session(phone_number)
        if session:
            session.update(updates)
            session["last_activity"] = datetime.now()
            logger.info(f"Updated session for {phone_number}")
            return True
        return False
    
    def add_to_conversation_history(self, phone_number: str, message_type: str, content: str):
        """
        Add message to conversation history
        """
        session = self.get_session(phone_number)
        if session:
            history_entry = {
                "timestamp": datetime.now().isoformat(),
                "type": message_type,
                "content": content
            }
            session["conversation_history"].append(history_entry)
            
            # Keep only last 50 messages to prevent memory bloat
            if len(session["conversation_history"]) > 50:
                session["conversation_history"] = session["conversation_history"][-50:]
    
    def end_session(self, phone_number: str) -> bool:
        """
        End a user session
        """
        if phone_number in self.sessions:
            del self.sessions[phone_number]
            logger.info(f"Ended session for {phone_number}")
            return True
        return False
    
    def _is_session_expired(self, session: Dict[str, Any]) -> bool:
        """
        Check if a session has expired
        """
        last_activity = session.get("last_activity")
        if last_activity:
            return datetime.now() - last_activity > self.session_timeout
        return True
    
    def cleanup_expired_sessions(self):
        """
        Remove expired sessions (call periodically)
        """
        expired_sessions = []
        
        for phone_number, session in self.sessions.items():
            if self._is_session_expired(session):
                expired_sessions.append(phone_number)
        
        for phone_number in expired_sessions:
            self.end_session(phone_number)
        
        if expired_sessions:
            logger.info(f"Cleaned up {len(expired_sessions)} expired sessions")
    
    def set_menu_state(self, phone_number: str, new_state: str) -> bool:
        """
        Set the current menu state and update navigation stack
        """
        session = self.get_session(phone_number)
        if session:
            old_state = session.get("current_menu_state", "MAIN")
            session["current_menu_state"] = new_state
            
            # Update navigation stack
            if new_state != "MAIN" and new_state not in session["menu_stack"]:
                session["menu_stack"].append(new_state)
            
            logger.info(f"Menu state changed: {old_state} -> {new_state} for {phone_number}")
            return True
        return False
    
    def go_back(self, phone_number: str) -> str:
        """
        Navigate back to previous menu state
        Returns the previous state
        """
        session = self.get_session(phone_number)
        if session and len(session["menu_stack"]) > 1:
            # Remove current state
            session["menu_stack"].pop()
            # Get previous state
            previous_state = session["menu_stack"][-1]
            session["current_menu_state"] = previous_state
            
            logger.info(f"Navigated back to: {previous_state} for {phone_number}")
            return previous_state
        else:
            # Default to MAIN if no stack
            if session:
                session["current_menu_state"] = "MAIN"
                session["menu_stack"] = ["MAIN"]
            return "MAIN"
    
    def get_menu_state(self, phone_number: str) -> str:
        """
        Get current menu state
        """
        session = self.get_session(phone_number)
        return session.get("current_menu_state", "MAIN") if session else "MAIN"
    
    def get_user_name(self, phone_number: str) -> str:
        """
        Get user's name from session
        """
        session = self.get_session(phone_number)
        return session.get("user_name", "there") if session else "there"
    
    def get_active_sessions_count(self) -> int:
        """
        Get count of active sessions
        """
        return len(self.sessions)