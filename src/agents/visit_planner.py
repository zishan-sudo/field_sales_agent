"""Visit Planner Agent for recommending daily customer visits."""

from typing import Any, Dict, List

from langchain_core.prompts import PromptTemplate
from langchain_core.language_models import BaseLanguageModel

from .base_agent import BaseAgent
from ..tools.crm_tool import CRMTool
from ..tools.erp_tool import ERPTool
from ..utils.logger import get_logger

logger = get_logger(__name__)


class VisitPlannerAgent(BaseAgent):
    """Agent that plans daily customer visits based on CRM/ERP data."""
    
    def __init__(self, llm: BaseLanguageModel, crm_tool: CRMTool, erp_tool: ERPTool):
        super().__init__(llm, tools=[crm_tool, erp_tool])
        self.crm_tool = crm_tool
        self.erp_tool = erp_tool
        
        # Visit planning prompt
        self.planning_prompt = PromptTemplate.from_template(
            """You are a field sales visit planning assistant. Your job is to analyze CRM and ERP data 
to recommend which customers a sales rep should visit today.

Consider these factors when ranking customers:
1. Churn risk score (higher = more urgent) - Weight: 0.4
2. Revenue potential (annual revenue, opportunity value) - Weight: 0.3
3. Days since last contact (longer = more urgent) - Weight: 0.2
4. Active opportunities in pipeline - Weight: 0.1

For each recommended customer, provide:
- Visit priority ranking (1-5)
- Clear rationale for the visit
- Suggested talking points
- Estimated revenue impact

CRM Data:
{crm_data}

ERP Data:
{erp_data}

User Query: {query}

Provide a concise, actionable visit plan with 3-5 top recommendations:"""
        )
    
    def get_system_prompt(self) -> str:
        return """You are a field sales visit planning assistant. Your job is to analyze CRM and ERP data 
to recommend which customers a sales rep should visit today.

Consider these factors when ranking customers:
1. Churn risk score (higher = more urgent)
2. Revenue potential (annual revenue, opportunity value)
3. Days since last contact (longer = more urgent)
4. Active opportunities in pipeline

For each recommended customer, provide:
- Visit priority ranking
- Clear rationale for the visit
- Suggested talking points
- Estimated revenue impact

Use the CRM and ERP tools to query customer data. Be specific and data-driven."""
    
    async def execute(self, query: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Execute visit planning workflow.
        
        Steps:
        1. Query CRM for high-risk accounts
        2. Query ERP for revenue/order data
        3. Rank customers by composite score
        4. Generate visit recommendations
        """
        try:
            if not self.validate_input(query):
                return {
                    "success": False,
                    "error": "Invalid query",
                    "result": None
                }
            
            logger.info(f"Executing visit planning for query: {query}")
            
            # Query CRM for high-risk accounts
            crm_queries = [
                "Show me customers with high churn risk (>0.6) sorted by risk score",
                "Find accounts not contacted in 30+ days with their revenue",
                "Show me high-value opportunities in negotiation stage"
            ]
            
            crm_results = []
            for crm_query in crm_queries:
                result = await self.crm_tool.execute(crm_query)
                if result["success"]:
                    crm_results.append(result["formatted_result"])
            
            # Query ERP for revenue/order data
            erp_queries = [
                "Show recent orders over $10,000 with customer details",
                "Which products are selling best this month?"
            ]
            
            erp_results = []
            for erp_query in erp_queries:
                result = await self.erp_tool.execute(erp_query)
                if result["success"]:
                    erp_results.append(result["formatted_result"])
            
            # Generate visit plan using LLM
            prompt = self.planning_prompt.format(
                crm_data="\n".join(crm_results),
                erp_data="\n".join(erp_results),
                query=query or "Plan my visits for today"
            )
            
            response = await self.llm.ainvoke(prompt)
            visit_plan = response.content.strip()
            
            # Format the response
            formatted_plan = self._format_visit_plan(visit_plan)
            
            result = {
                "success": True,
                "query": query,
                "visit_plan": visit_plan,
                "formatted_plan": formatted_plan,
                "crm_data": crm_results,
                "erp_data": erp_results,
                "metadata": {
                    "agent": "visit_planner",
                    "tools_used": ["crm_tool", "erp_tool"]
                }
            }
            
            self.log_execution(query, result)
            return result
            
        except Exception as e:
            logger.error(f"Error in visit planning: {e}")
            return {
                "success": False,
                "error": str(e),
                "result": None
            }
    
    def _format_visit_plan(self, plan: str) -> str:
        """Format the visit plan for voice presentation."""
        # Clean up any markdown formatting
        lines = plan.split('\n')
        formatted_lines = []
        
        for line in lines:
            line = line.strip()
            if line:
                # Remove markdown formatting
                line = line.replace('**', '').replace('*', '').replace('##', '')
                # Ensure it's a complete sentence for voice
                if not line.endswith('.'):
                    line += '.'
                formatted_lines.append(line)
        
        return ' '.join(formatted_lines)
