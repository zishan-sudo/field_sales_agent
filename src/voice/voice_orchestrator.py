"""Voice workflow orchestrator for coordinating voice interactions."""

import asyncio
from typing import Dict, Any, Optional

from ..agents.visit_planner import VisitPlannerAgent
from ..agents.meeting_prep import MeetingPrepAgent
from ..agents.call_summarizer import CallSummarizerAgent
from ..tools.crm_tool import CRMTool
from ..tools.erp_tool import ERPTool
from ..utils.logger import get_logger

logger = get_logger(__name__)


class VoiceOrchestrator:
    """Orchestrates voice interactions between user and agents."""
    
    def __init__(self):
        self.agents: Dict[str, Any] = {}
        self.tools: Dict[str, Any] = {}
        self.session_state: Dict[str, Any] = {}
    
    async def initialize(self):
        """Initialize all agents and tools."""
        from langchain_openai import ChatOpenAI
        from ..utils.config import get_settings
        
        settings = get_settings()
        llm = ChatOpenAI(model=settings.default_llm_model, temperature=0.0)
        
        # Initialize tools
        self.tools["crm"] = CRMTool("./data/crm.db", llm)
        self.tools["erp"] = ERPTool("./data/erp.db", llm)
        
        # Initialize agents
        self.agents["visit_planner"] = VisitPlannerAgent(llm, self.tools["crm"], self.tools["erp"])
        self.agents["meeting_prep"] = MeetingPrepAgent(llm, self.tools["crm"], self.tools["erp"])
        self.agents["call_summarizer"] = CallSummarizerAgent(llm)
        
        logger.info("Voice orchestrator initialized")
    
    def detect_intent(self, text: str) -> str:
        """Detect the user's intent from text."""
        text_lower = text.lower()
        
        # Visit planning keywords
        visit_keywords = ["plan", "visit", "schedule", "day", "today", "week"]
        # Meeting preparation keywords
        meeting_keywords = ["prepare", "meeting", "prep", "ready", "company"]
        # Call summarization keywords
        call_keywords = ["summarize", "summary", "call", "notes", "recap", "transcript"]
        
        if any(keyword in text_lower for keyword in visit_keywords):
            return "visit_planner"
        elif any(keyword in text_lower for keyword in meeting_keywords):
            return "meeting_prep"
        elif any(keyword in text_lower for keyword in call_keywords):
            return "call_summarizer"
        else:
            return "general"
    
    async def process_request(self, text: str, session_id: Optional[str] = None) -> Dict[str, Any]:
        """Process a user request and return response."""
        try:
            # Detect intent
            intent = self.detect_intent(text)
            logger.info(f"Detected intent: {intent} for text: {text[:50]}...")
            
            # Update session state
            if session_id:
                if session_id not in self.session_state:
                    self.session_state[session_id] = {}
                self.session_state[session_id]["last_intent"] = intent
                self.session_state[session_id]["last_query"] = text
            
            # Route to appropriate agent
            if intent in self.agents:
                agent = self.agents[intent]
                result = await agent.execute(text)
                
                if result["success"]:
                    response_text = self._extract_response_text(result, intent)
                    return {
                        "success": True,
                        "response": response_text,
                        "intent": intent,
                        "metadata": result.get("metadata", {})
                    }
                else:
                    return {
                        "success": False,
                        "response": f"Sorry, I encountered an error: {result['error']}",
                        "intent": intent,
                        "error": result['error']
                    }
            else:
                # General response
                return {
                    "success": True,
                    "response": "I can help you plan visits, prepare for meetings, or summarize calls. What would you like to do?",
                    "intent": "general"
                }
                
        except Exception as e:
            logger.error(f"Error processing request: {e}")
            return {
                "success": False,
                "response": "Sorry, I encountered an error while processing your request.",
                "error": str(e)
            }
    
    def _extract_response_text(self, result: Dict[str, Any], intent: str) -> str:
        """Extract the appropriate response text based on intent."""
        if intent == "visit_planner":
            return result.get("formatted_plan", "I've created a visit plan for you.")
        elif intent == "meeting_prep":
            return result.get("formatted_prep", "I've prepared you for the meeting.")
        elif intent == "call_summarizer":
            return result.get("formatted_summary", "I've summarized the call.")
        else:
            return result.get("response", "I've processed your request.")
    
    def get_session_context(self, session_id: str) -> Dict[str, Any]:
        """Get the context for a specific session."""
        return self.session_state.get(session_id, {})
    
    def clear_session(self, session_id: str):
        """Clear the session state."""
        if session_id in self.session_state:
            del self.session_state[session_id]


# Global orchestrator instance
orchestrator = VoiceOrchestrator()
