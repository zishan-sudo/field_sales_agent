"""Meeting Prep Agent for generating talking points for customer meetings."""

from typing import Any, Dict, Optional

from langchain_core.prompts import PromptTemplate
from langchain_core.language_models import BaseLanguageModel

from .base_agent import BaseAgent
from ..tools.crm_tool import CRMTool
from ..tools.erp_tool import ERPTool
from ..utils.validators import extract_company_from_query
from ..utils.logger import get_logger

logger = get_logger(__name__)


class MeetingPrepAgent(BaseAgent):
    """Agent that prepares talking points for customer meetings."""
    
    def __init__(self, llm: BaseLanguageModel, crm_tool: CRMTool, erp_tool: ERPTool):
        super().__init__(llm, tools=[crm_tool, erp_tool])
        self.crm_tool = crm_tool
        self.erp_tool = erp_tool
        
        # Meeting preparation prompt
        self.prep_prompt = PromptTemplate.from_template(
            """You are a meeting preparation assistant for field sales reps. When given a customer name,
you help the rep prepare by providing context-aware talking points.

Your preparation should include:
1. Account Overview: Company size, industry, relationship duration, current status
2. Recent Activity: Latest orders, interactions, opportunities
3. Risk Factors: Churn signals, overdue payments, declining engagement
4. Opportunities: Upsell/cross-sell recommendations based on purchase patterns
5. Suggested Talking Points: 3-5 specific discussion items

CRM Data:
{crm_data}

ERP Data:
{erp_data}

Company: {company_name}

Generate concise, actionable talking points for the meeting:"""
        )
    
    def get_system_prompt(self) -> str:
        return """You are a meeting preparation assistant for field sales reps. When given a customer name,
you help the rep prepare by providing context-aware talking points.

Your preparation should include:
1. Account Overview: Company size, industry, relationship duration, current status
2. Recent Activity: Latest orders, interactions, opportunities
3. Risk Factors: Churn signals, overdue payments, declining engagement
4. Opportunities: Upsell/cross-sell recommendations based on purchase patterns
5. Suggested Talking Points: 3-5 specific discussion items

Use the CRM and ERP tools to gather comprehensive account information.
Be concise and actionable - the rep needs quick, practical insights."""
    
    async def execute(self, query: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Execute meeting preparation workflow.
        
        Steps:
        1. Extract account identifier from query
        2. Query CRM for account profile
        3. Query ERP for order history
        4. Generate talking points
        """
        try:
            if not self.validate_input(query):
                return {
                    "success": False,
                    "error": "Invalid query",
                    "result": None
                }
            
            logger.info(f"Executing meeting prep for query: {query}")
            
            # Extract company name from query
            company_name = extract_company_from_query(query)
            if not company_name:
                return {
                    "success": False,
                    "error": "Could not identify company name from query",
                    "result": None
                }
            
            # Query CRM for account information
            crm_queries = [
                f"Show me account information for {company_name}",
                f"Find recent opportunities for {company_name}",
                f"Get recent sales notes for {company_name}"
            ]
            
            crm_results = []
            for crm_query in crm_queries:
                result = await self.crm_tool.execute(crm_query)
                if result["success"]:
                    crm_results.append(result["formatted_result"])
            
            # Query ERP for order history
            erp_queries = [
                f"Show recent orders for {company_name}",
                f"What products has {company_name} purchased recently?"
            ]
            
            erp_results = []
            for erp_query in erp_queries:
                result = await self.erp_tool.execute(erp_query)
                if result["success"]:
                    erp_results.append(result["formatted_result"])
            
            # Generate meeting preparation using LLM
            prompt = self.prep_prompt.format(
                crm_data="\n".join(crm_results),
                erp_data="\n".join(erp_results),
                company_name=company_name
            )
            
            response = await self.llm.ainvoke(prompt)
            meeting_prep = response.content.strip()
            
            # Format the response
            formatted_prep = self._format_meeting_prep(meeting_prep, company_name)
            
            result = {
                "success": True,
                "query": query,
                "company_name": company_name,
                "meeting_prep": meeting_prep,
                "formatted_prep": formatted_prep,
                "crm_data": crm_results,
                "erp_data": erp_results,
                "metadata": {
                    "agent": "meeting_prep",
                    "tools_used": ["crm_tool", "erp_tool"]
                }
            }
            
            self.log_execution(query, result)
            return result
            
        except Exception as e:
            logger.error(f"Error in meeting preparation: {e}")
            return {
                "success": False,
                "error": str(e),
                "result": None
            }
    
    def _format_meeting_prep(self, prep: str, company_name: str) -> str:
        """Format the meeting preparation for voice presentation."""
        # Clean up any markdown formatting
        lines = prep.split('\n')
        formatted_lines = []
        
        for line in lines:
            line = line.strip()
            if line and not line.startswith('#'):
                # Remove markdown formatting
                line = line.replace('**', '').replace('*', '').replace('##', '').replace('-', '')
                # Ensure it's a complete sentence for voice
                if not line.endswith('.'):
                    line += '.'
                formatted_lines.append(line)
        
        # Add a clear introduction
        intro = f"Here's your meeting preparation for {company_name}. "
        return intro + ' '.join(formatted_lines)
