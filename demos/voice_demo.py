"""Voice demo for the field sales agent using LiveKit."""

import asyncio
import os
from typing import Optional

from livekit import rtc
from livekit.agents import AutoSubscribe, JobContext, WorkerOptions, cli
from livekit.agents.voice_assistant import VoiceAssistant
from livekit.plugins import openai

from src.agents.visit_planner import VisitPlannerAgent
from src.agents.meeting_prep import MeetingPrepAgent
from src.agents.call_summarizer import CallSummarizerAgent
from src.tools.crm_tool import CRMTool
from src.tools.erp_tool import ERPTool
from src.utils.config import get_settings
from src.utils.logger import get_logger

logger = get_logger(__name__)


class VoiceDemoAgent:
    """Voice demo agent with LiveKit integration."""
    
    def __init__(self):
        self.settings = get_settings()
        self.agents = {}
        self.tools = {}
        self.assistant: Optional[VoiceAssistant] = None
    
    async def initialize(self):
        """Initialize all components."""
        logger.info("Initializing voice demo agent...")
        
        # Initialize LLM
        llm = openai.LLM(model=self.settings.default_llm_model)
        
        # Initialize tools
        self.tools["crm"] = CRMTool("./data/crm.db", llm)
        self.tools["erp"] = ERPTool("./data/erp.db", llm)
        
        # Initialize agents
        self.agents["visit_planner"] = VisitPlannerAgent(llm, self.tools["crm"], self.tools["erp"])
        self.agents["meeting_prep"] = MeetingPrepAgent(llm, self.tools["crm"], self.tools["erp"])
        self.agents["call_summarizer"] = CallSummarizerAgent(llm)
        
        logger.info("Voice demo agent initialized")
    
    def detect_intent(self, text: str) -> str:
        """Detect user intent from text."""
        text_lower = text.lower()
        
        if any(keyword in text_lower for keyword in ["plan", "visit", "schedule", "day"]):
            return "visit_planner"
        elif any(keyword in text_lower for keyword in ["prepare", "meeting", "prep", "ready"]):
            return "meeting_prep"
        elif any(keyword in text_lower for keyword in ["summarize", "summary", "call", "notes"]):
            return "call_summarizer"
        else:
            return "general"
    
    async def process_request(self, text: str) -> str:
        """Process user request and return response."""
        try:
            intent = self.detect_intent(text)
            logger.info(f"Detected intent: {intent}")
            
            if intent in self.agents:
                agent = self.agents[intent]
                result = await agent.execute(text)
                
                if result["success"]:
                    return self._extract_response(result, intent)
                else:
                    return f"Sorry, I encountered an error: {result['error']}"
            else:
                return "I can help you plan visits, prepare for meetings, or summarize calls. What would you like to do?"
                
        except Exception as e:
            logger.error(f"Error processing request: {e}")
            return "Sorry, I encountered an error while processing your request."
    
    def _extract_response(self, result: dict, intent: str) -> str:
        """Extract response text from agent result."""
        if intent == "visit_planner":
            return result.get("formatted_plan", "I've created a visit plan for you.")
        elif intent == "meeting_prep":
            return result.get("formatted_prep", "I've prepared you for the meeting.")
        elif intent == "call_summarizer":
            return result.get("formatted_summary", "I've summarized the call.")
        else:
            return result.get("response", "I've processed your request.")
    
    async def entrypoint(self, ctx: JobContext):
        """Main entry point for LiveKit agent."""
        logger.info("Starting voice demo agent")
        
        # Initialize components
        await self.initialize()
        
        # Connect to room
        await ctx.connect(auto_subscribe=AutoSubscribe.AUDIO_ONLY)
        logger.info(f"Connected to room: {ctx.room.name}")
        
        # Create voice assistant
        self.assistant = VoiceAssistant(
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
            fnc_ctx={
                "process_request": self.process_request
            }
        )
        
        # Start assistant
        self.assistant.start(ctx.room)
        logger.info("Voice assistant started")
        
        # Handle session
        await self._handle_session(ctx)
    
    def _get_system_prompt(self) -> str:
        """Get system prompt for voice assistant."""
        return """You are a voice assistant for field sales representatives. You help them:
- Plan their daily customer visits
- Prepare for meetings with specific customers  
- Capture and summarize sales call notes
- Query customer and order data

Be concise in your responses since this is voice interaction. Focus on actionable insights."""
    
    async def _handle_session(self, ctx: JobContext):
        """Handle the voice session."""
        logger.info("Handling voice session")
        
        try:
            # Keep session alive
            while True:
                await asyncio.sleep(1)
                
                # Check if room is still connected
                if not ctx.room.is_connected:
                    logger.info("Room disconnected, ending session")
                    break
                    
        except Exception as e:
            logger.error(f"Error in session handling: {e}")
            raise


# Create agent instance
voice_agent = VoiceDemoAgent()


if __name__ == "__main__":
    # Check for required environment variables
    settings = get_settings()
    
    if settings.openai_api_key == "sk-placeholder-key-for-testing":
        print("❌ Error: Please set a valid OPENAI_API_KEY in .env file")
        print("The voice demo requires a real OpenAI API key to work.")
        sys.exit(1)
    
    print("🎙️  Starting Voice Demo Agent...")
    print("📡 Make sure LiveKit server is running: docker-compose up -d livekit")
    print("🌐 Open http://localhost:8080 to test voice interaction")
    print("🔑 Room name will be printed when agent connects")
    
    # Run the agent
    cli.run_app(WorkerOptions(entrypoint=voice_agent.entrypoint))
