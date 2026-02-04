"""LiveKit voice agent for field sales assistant."""

import asyncio
from typing import Dict, Any

from livekit import rtc
from livekit.agents import AutoSubscribe, JobContext, WorkerOptions, cli, llm
from livekit.agents.voice_assistant import VoiceAssistant
from livekit.plugins import openai

from ..agents.visit_planner import VisitPlannerAgent
from ..agents.meeting_prep import MeetingPrepAgent
from ..agents.call_summarizer import CallSummarizerAgent
from ..tools.crm_tool import CRMTool
from ..tools.erp_tool import ERPTool
from ..utils.config import get_settings
from ..utils.logger import get_logger

logger = get_logger(__name__)


class FieldSalesVoiceAgent:
    """LiveKit-based voice agent for field sales."""
    
    def __init__(self):
        self.settings = get_settings()
        self.agents = {}
        self.tools = {}
        
    async def initialize(self):
        """Initialize agents and tools."""
        # Initialize LLM
        llm_instance = openai.LLM(model=self.settings.default_llm_model)
        
        # Initialize tools
        self.tools["crm"] = CRMTool("./data/crm.db", llm_instance)
        self.tools["erp"] = ERPTool("./data/erp.db", llm_instance)
        
        # Initialize agents
        self.agents["visit_planner"] = VisitPlannerAgent(llm_instance, self.tools["crm"], self.tools["erp"])
        self.agents["meeting_prep"] = MeetingPrepAgent(llm_instance, self.tools["crm"], self.tools["erp"])
        self.agents["call_summarizer"] = CallSummarizerAgent(llm_instance)
        
        logger.info("Voice agent initialized with all agents and tools")
    
    def _detect_intent(self, text: str) -> str:
        """Detect the user's intent from text."""
        text_lower = text.lower()
        
        if any(keyword in text_lower for keyword in ["plan", "visit", "schedule", "day"]):
            return "visit_planner"
        elif any(keyword in text_lower for keyword in ["prepare", "meeting", "prep", "ready"]):
            return "meeting_prep"
        elif any(keyword in text_lower for keyword in ["summarize", "summary", "call", "notes", "recap"]):
            return "call_summarizer"
        else:
            return "general"
    
    async def _process_request(self, text: str) -> str:
        """Process user request and return response."""
        try:
            # Detect intent
            intent = self._detect_intent(text)
            logger.info(f"Detected intent: {intent}")
            
            # Route to appropriate agent
            if intent in self.agents:
                agent = self.agents[intent]
                result = await agent.execute(text)
                
                if result["success"]:
                    return result.get("formatted_plan") or result.get("formatted_prep") or result.get("formatted_summary") or "I've processed your request."
                else:
                    return f"Sorry, I encountered an error: {result['error']}"
            else:
                # General response
                return "I can help you plan visits, prepare for meetings, or summarize calls. What would you like to do?"
                
        except Exception as e:
            logger.error(f"Error processing request: {e}")
            return "Sorry, I encountered an error while processing your request."
    
    async def entrypoint(self, ctx: JobContext):
        """Main entry point for LiveKit agent."""
        logger.info("Starting voice agent entrypoint")
        
        # Initialize agents and tools
        await self.initialize()
        
        # Connect to room
        await ctx.connect(auto_subscribe=AutoSubscribe.AUDIO_ONLY)
        logger.info(f"Connected to room: {ctx.room.name}")
        
        # Setup voice assistant
        assistant = VoiceAssistant(
            vad=rtc.VAD.DEFAULT,
            stt=openai.STT(),
            llm=openai.LLM(model=self.settings.default_llm_model),
            tts=openai.TTS(voice=self.settings.voice_model),
            chat_ctx=llm.ChatContext(
                messages=[
                    llm.ChatMessage(
                        role="system",
                        content=self._get_system_prompt()
                    )
                ]
            ),
            fnc_ctx=self._create_function_context()
        )
        
        # Start assistant
        assistant.start(ctx.room)
        logger.info("Voice assistant started")
        
        # Handle session
        await self._handle_session(ctx, assistant)
    
    def _get_system_prompt(self) -> str:
        """Get the system prompt for the voice assistant."""
        return """You are a voice assistant for field sales representatives. You help them:
- Plan their daily customer visits
- Prepare for meetings with specific customers  
- Capture and summarize sales call notes
- Query customer and order data

Be concise in your responses since this is voice interaction. Focus on actionable insights."""
    
    def _create_function_context(self):
        """Create function context for the voice assistant."""
        return {
            "process_request": self._process_request
        }
    
    async def _handle_session(self, ctx: JobContext, assistant: VoiceAssistant):
        """Handle ongoing voice session."""
        logger.info("Handling voice session")
        
        # Keep the session alive
        while True:
            try:
                await asyncio.sleep(1)
                
                # Check if room is still active
                if not ctx.room.is_connected():
                    logger.info("Room disconnected, ending session")
                    break
                    
            except Exception as e:
                logger.error(f"Error in session handling: {e}")
                break


# Create global agent instance
voice_agent = FieldSalesVoiceAgent()


if __name__ == "__main__":
    cli.run_app(WorkerOptions(entrypoint=voice_agent.entrypoint))
