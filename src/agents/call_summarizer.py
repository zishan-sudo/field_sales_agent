"""Call Summarizer Agent for converting voice transcripts to CRM-style notes."""

from typing import Any, Dict

from langchain_core.prompts import PromptTemplate
from langchain_core.language_models import BaseLanguageModel
from pydantic import BaseModel, Field

from .base_agent import BaseAgent
from ..utils.logger import get_logger

logger = get_logger(__name__)


class CallSummary(BaseModel):
    """Structured call summary output."""
    account_name: str = Field(description="Customer/account name mentioned")
    summary: str = Field(description="Brief summary of the call")
    key_points: list[str] = Field(description="3-5 key discussion points")
    decisions_made: list[str] = Field(description="Decisions or commitments made")
    objections: list[str] = Field(description="Customer objections or concerns raised")
    next_steps: list[str] = Field(description="Follow-up actions with owners and dates")
    sentiment: str = Field(description="Overall sentiment: positive, neutral, or negative")
    suggested_followup_date: str = Field(description="Recommended follow-up date")


class CallSummarizerAgent(BaseAgent):
    """Agent that converts call transcripts into CRM-style notes."""
    
    def __init__(self, llm: BaseLanguageModel):
        super().__init__(llm)
        
        # Call summarization prompt
        self.summary_prompt = PromptTemplate.from_template(
            """You are a sales call note-taking assistant. You convert voice call transcripts 
into structured CRM notes.

Extract and organize:
1. Account/customer name
2. Brief summary (2-3 sentences)
3. Key discussion points
4. Decisions or commitments made
5. Customer objections/concerns
6. Next steps with clear ownership and deadlines
7. Overall sentiment (positive/neutral/negative)
8. Recommended follow-up date

Be factual and concise. Don't invent information not present in the transcript.

Call Transcript:
{transcript}

Generate a structured call summary in JSON format:"""
        )
    
    def get_system_prompt(self) -> str:
        return """You are a sales call note-taking assistant. You convert voice call transcripts 
into structured CRM notes.

Extract and organize:
1. Account/customer name
2. Brief summary (2-3 sentences)
3. Key discussion points
4. Decisions or commitments made
5. Customer objections/concerns
6. Next steps with clear ownership and deadlines
7. Overall sentiment (positive/neutral/negative)
8. Recommended follow-up date

Be factual and concise. Don't invent information not present in the transcript."""
    
    async def execute(self, query: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Execute call summarization workflow.
        
        Input: Call transcript (from ASR or text)
        Output: Structured CRM note
        """
        try:
            if not self.validate_input(query):
                return {
                    "success": False,
                    "error": "Invalid transcript provided",
                    "result": None
                }
            
            logger.info(f"Executing call summarization for transcript length: {len(query)}")
            
            # Generate call summary using LLM
            prompt = self.summary_prompt.format(transcript=query)
            
            response = await self.llm.ainvoke(prompt)
            summary_text = response.content.strip()
            
            # Parse the structured output
            try:
                # Try to extract JSON from the response
                import json
                import re
                
                # Look for JSON in the response
                json_match = re.search(r'\{.*\}', summary_text, re.DOTALL)
                if json_match:
                    json_str = json_match.group()
                    summary_data = json.loads(json_str)
                else:
                    # Fallback: create a basic structure
                    summary_data = {
                        "account_name": "Unknown",
                        "summary": summary_text[:200],
                        "key_points": [],
                        "decisions_made": [],
                        "objections": [],
                        "next_steps": [],
                        "sentiment": "neutral",
                        "suggested_followup_date": "Next week"
                    }
                
                # Validate with Pydantic
                call_summary = CallSummary(**summary_data)
                
            except Exception as e:
                logger.warning(f"Could not parse structured output: {e}")
                # Create a basic summary
                call_summary = CallSummary(
                    account_name="Unknown",
                    summary=summary_text[:200] + "..." if len(summary_text) > 200 else summary_text,
                    key_points=[],
                    decisions_made=[],
                    objections=[],
                    next_steps=[],
                    sentiment="neutral",
                    suggested_followup_date="Next week"
                )
            
            # Format the response
            formatted_summary = self._format_call_summary(call_summary)
            
            result = {
                "success": True,
                "query": "call_summarization",
                "transcript": query,
                "summary": call_summary.dict(),
                "formatted_summary": formatted_summary,
                "metadata": {
                    "agent": "call_summarizer",
                    "transcript_length": len(query)
                }
            }
            
            self.log_execution("call_summarization", result)
            return result
            
        except Exception as e:
            logger.error(f"Error in call summarization: {e}")
            return {
                "success": False,
                "error": str(e),
                "result": None
            }
    
    def _format_call_summary(self, summary: CallSummary) -> str:
        """Format the call summary for voice presentation."""
        lines = [
            f"Call summary for {summary.account_name}.",
            f"Overall sentiment: {summary.sentiment}.",
            f"Summary: {summary.summary}",
        ]
        
        if summary.key_points:
            lines.append("Key points:")
            for point in summary.key_points[:3]:  # Limit to 3 for voice
                lines.append(f"- {point}")
        
        if summary.decisions_made:
            lines.append("Decisions made:")
            for decision in summary.decisions_made[:2]:  # Limit to 2 for voice
                lines.append(f"- {decision}")
        
        if summary.next_steps:
            lines.append("Next steps:")
            for step in summary.next_steps[:2]:  # Limit to 2 for voice
                lines.append(f"- {step}")
        
        lines.append(f"Suggested follow-up: {summary.suggested_followup_date}.")
        
        return ' '.join(lines)
