"""Pydantic schemas for API requests and responses."""

from typing import List, Optional
from pydantic import BaseModel, Field


class VisitPlanRequest(BaseModel):
    """Request model for visit planning."""
    date: Optional[str] = Field(None, description="Date for planning (YYYY-MM-DD format)")
    region: Optional[str] = Field(None, description="Filter by region")
    rep_id: Optional[str] = Field(None, description="Sales rep ID")
    max_visits: int = Field(5, description="Maximum number of visits to recommend")


class MeetingPrepRequest(BaseModel):
    """Request model for meeting preparation."""
    company_name: str = Field(..., description="Company name to prepare for")
    rep_id: Optional[str] = Field(None, description="Sales rep ID")
    include_history: bool = Field(True, description="Include account history")


class CallSummaryRequest(BaseModel):
    """Request model for call summarization."""
    transcript: str = Field(..., description="Call transcript text")
    account_id: Optional[str] = Field(None, description="Account ID if known")
    account_name: Optional[str] = Field(None, description="Account name if known")


class ToolQueryRequest(BaseModel):
    """Request model for direct tool queries."""
    query: str = Field(..., description="Natural language query")
    tool: str = Field(..., description="Tool to use: 'crm' or 'erp'")


class VisitPlanResponse(BaseModel):
    """Response model for visit planning."""
    success: bool
    visit_plan: str
    recommendations: List[str]
    metadata: dict


class MeetingPrepResponse(BaseModel):
    """Response model for meeting preparation."""
    success: bool
    company_name: str
    meeting_prep: str
    talking_points: List[str]
    metadata: dict


class CallSummaryResponse(BaseModel):
    """Response model for call summarization."""
    success: bool
    summary: dict
    formatted_summary: str
    metadata: dict


class ToolQueryResponse(BaseModel):
    """Response model for tool queries."""
    success: bool
    query: str
    result: str
    sql: Optional[str] = None
    metadata: dict


class ErrorResponse(BaseModel):
    """Response model for errors."""
    success: bool = False
    error: str
    details: Optional[dict] = None


class HealthResponse(BaseModel):
    """Response model for health check."""
    status: str
    version: str
    components: dict
