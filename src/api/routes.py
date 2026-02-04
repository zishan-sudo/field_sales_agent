"""API routes for the field sales agent."""

import asyncio
from typing import Dict, Any

from fastapi import APIRouter, HTTPException
from langchain_openai import ChatOpenAI

from .schemas import (
    VisitPlanRequest, VisitPlanResponse,
    MeetingPrepRequest, MeetingPrepResponse,
    CallSummaryRequest, CallSummaryResponse,
    ToolQueryRequest, ToolQueryResponse,
    ErrorResponse
)
from ..agents.visit_planner import VisitPlannerAgent
from ..agents.meeting_prep import MeetingPrepAgent
from ..agents.call_summarizer import CallSummarizerAgent
from ..tools.crm_tool import CRMTool
from ..tools.erp_tool import ERPTool
from ..utils.config import get_settings
from ..utils.logger import get_logger

logger = get_logger(__name__)
router = APIRouter()
settings = get_settings()

# Global instances (initialized on startup)
llm = None
visit_planner = None
meeting_prep = None
call_summarizer = None
crm_tool = None
erp_tool = None


def initialize_agents():
    """Initialize all agents and tools."""
    global llm, visit_planner, meeting_prep, call_summarizer, crm_tool, erp_tool
    
    if llm is None:
        llm = ChatOpenAI(
            model=settings.default_llm_model,
            temperature=0.0,
            api_key=settings.openai_api_key
        )
        
        # Initialize tools
        crm_tool = CRMTool("./data/crm.db", llm)
        erp_tool = ERPTool("./data/erp.db", llm)
        
        # Initialize agents
        visit_planner = VisitPlannerAgent(llm, crm_tool, erp_tool)
        meeting_prep = MeetingPrepAgent(llm, crm_tool, erp_tool)
        call_summarizer = CallSummarizerAgent(llm)
        
        logger.info("API agents initialized")


@router.post("/plan-visits", response_model=VisitPlanResponse)
async def plan_visits(request: VisitPlanRequest):
    """Plan daily customer visits."""
    try:
        initialize_agents()
        
        # Build query from request
        query_parts = ["Plan my visits"]
        if request.date:
            query_parts.append(f"for {request.date}")
        if request.region:
            query_parts.append(f"in {request.region}")
        if request.max_visits != 5:
            query_parts.append(f"show top {request.max_visits}")
        
        query = " ".join(query_parts)
        
        # Execute visit planning
        result = await visit_planner.execute(query)
        
        if result["success"]:
            return VisitPlanResponse(
                success=True,
                visit_plan=result["visit_plan"],
                recommendations=[result["formatted_plan"]],
                metadata=result.get("metadata", {})
            )
        else:
            raise HTTPException(status_code=500, detail=result["error"])
            
    except Exception as e:
        logger.error(f"Error in plan_visits: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/prepare-meeting", response_model=MeetingPrepResponse)
async def prepare_meeting(request: MeetingPrepRequest):
    """Prepare talking points for customer meeting."""
    try:
        initialize_agents()
        
        # Build query
        query = f"Prepare me for {request.company_name}"
        
        # Execute meeting preparation
        result = await meeting_prep.execute(query)
        
        if result["success"]:
            return MeetingPrepResponse(
                success=True,
                company_name=result["company_name"],
                meeting_prep=result["meeting_prep"],
                talking_points=[result["formatted_prep"]],
                metadata=result.get("metadata", {})
            )
        else:
            raise HTTPException(status_code=500, detail=result["error"])
            
    except Exception as e:
        logger.error(f"Error in prepare_meeting: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/summarize-call", response_model=CallSummaryResponse)
async def summarize_call(request: CallSummaryRequest):
    """Summarize sales call transcript."""
    try:
        initialize_agents()
        
        # Execute call summarization
        result = await call_summarizer.execute(request.transcript)
        
        if result["success"]:
            return CallSummaryResponse(
                success=True,
                summary=result["summary"],
                formatted_summary=result["formatted_summary"],
                metadata=result.get("metadata", {})
            )
        else:
            raise HTTPException(status_code=500, detail=result["error"])
            
    except Exception as e:
        logger.error(f"Error in summarize_call: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/query", response_model=ToolQueryResponse)
async def query_database(request: ToolQueryRequest):
    """Query CRM or ERP database directly."""
    try:
        initialize_agents()
        
        # Select appropriate tool
        if request.tool.lower() == "crm":
            tool = crm_tool
        elif request.tool.lower() == "erp":
            tool = erp_tool
        else:
            raise HTTPException(status_code=400, detail="Invalid tool. Use 'crm' or 'erp'")
        
        # Execute query
        result = await tool.execute(request.query)
        
        if result["success"]:
            return ToolQueryResponse(
                success=True,
                query=request.query,
                result=result["formatted_result"],
                sql=result.get("sql"),
                metadata=result.get("metadata", {})
            )
        else:
            raise HTTPException(status_code=500, detail=result["error"])
            
    except Exception as e:
        logger.error(f"Error in query_database: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/agents/status")
async def get_agents_status():
    """Get status of all agents."""
    try:
        initialize_agents()
        
        return {
            "status": "ready",
            "agents": {
                "visit_planner": "ready",
                "meeting_prep": "ready",
                "call_summarizer": "ready"
            },
            "tools": {
                "crm": "ready",
                "erp": "ready"
            }
        }
    except Exception as e:
        logger.error(f"Error getting agents status: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/database/stats")
async def get_database_stats():
    """Get database statistics."""
    try:
        # Query CRM stats
        crm_result = await crm_tool.execute("SELECT COUNT(*) as total_accounts FROM accounts")
        erp_result = await erp_tool.execute("SELECT COUNT(*) as total_products FROM products")
        
        return {
            "crm": {
                "total_accounts": crm_result.get("result", "0"),
                "status": "connected"
            },
            "erp": {
                "total_products": erp_result.get("result", "0"),
                "status": "connected"
            }
        }
    except Exception as e:
        logger.error(f"Error getting database stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))
