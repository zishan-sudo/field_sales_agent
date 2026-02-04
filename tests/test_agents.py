"""Unit tests for field sales agents."""

import pytest
import asyncio
from unittest.mock import AsyncMock, MagicMock, patch

from src.agents.visit_planner import VisitPlannerAgent
from src.agents.meeting_prep import MeetingPrepAgent
from src.agents.call_summarizer import CallSummarizerAgent


class TestVisitPlannerAgent:
    """Test cases for Visit Planner agent."""
    
    @pytest.fixture
    def mock_llm(self):
        """Mock LLM instance."""
        llm = AsyncMock()
        response = MagicMock()
        response.content = "Visit Plan: 1. ACC001 - High churn risk, 2. ACC002 - Large opportunity"
        llm.ainvoke.return_value = response
        return llm
    
    @pytest.fixture
    def mock_crm_tool(self):
        """Mock CRM tool."""
        tool = AsyncMock()
        tool.execute.return_value = {
            "success": True,
            "formatted_result": "High risk accounts: ACC001, ACC002",
            "sql": "SELECT * FROM accounts WHERE churn_risk_score > 0.6"
        }
        return tool
    
    @pytest.fixture
    def mock_erp_tool(self):
        """Mock ERP tool."""
        tool = AsyncMock()
        tool.execute.return_value = {
            "success": True,
            "formatted_result": "Recent orders: ORD001, ORD002",
            "sql": "SELECT * FROM orders"
        }
        return tool
    
    @pytest.fixture
    def visit_planner(self, mock_llm, mock_crm_tool, mock_erp_tool):
        """Create visit planner instance."""
        return VisitPlannerAgent(mock_llm, mock_crm_tool, mock_erp_tool)
    
    @pytest.mark.asyncio
    async def test_execute_valid_query(self, visit_planner):
        """Test executing a valid visit planning query."""
        result = await visit_planner.execute("Plan my visits for today")
        
        assert result["success"] is True
        assert "visit_plan" in result
        assert "formatted_plan" in result
        assert "crm_data" in result
        assert "erp_data" in result
    
    @pytest.mark.asyncio
    async def test_execute_invalid_query(self, visit_planner):
        """Test executing an invalid query."""
        result = await visit_planner.execute("")
        
        assert result["success"] is False
        assert "error" in result
    
    def test_get_system_prompt(self, visit_planner):
        """Test getting system prompt."""
        prompt = visit_planner.get_system_prompt()
        assert "field sales visit planning" in prompt.lower()
        assert "churn risk" in prompt.lower()
    
    def test_validate_input(self, visit_planner):
        """Test input validation."""
        assert visit_planner.validate_input("Plan my visits") is True
        assert visit_planner.validate_input("") is False
        assert visit_planner.validate_input("   ") is False
        assert visit_planner.validate_input(None) is False


class TestMeetingPrepAgent:
    """Test cases for Meeting Prep agent."""
    
    @pytest.fixture
    def mock_llm(self):
        """Mock LLM instance."""
        llm = AsyncMock()
        response = MagicMock()
        response.content = "Meeting Prep: Account overview, recent activity, talking points"
        llm.ainvoke.return_value = response
        return llm
    
    @pytest.fixture
    def mock_crm_tool(self):
        """Mock CRM tool."""
        tool = AsyncMock()
        tool.execute.return_value = {
            "success": True,
            "formatted_result": "Account info: Acme Corp, Technology industry",
            "sql": "SELECT * FROM accounts WHERE company_name = 'Acme Corp'"
        }
        return tool
    
    @pytest.fixture
    def mock_erp_tool(self):
        """Mock ERP tool."""
        tool = AsyncMock()
        tool.execute.return_value = {
            "success": True,
            "formatted_result": "Recent orders: ORD001, ORD002",
            "sql": "SELECT * FROM orders WHERE account_id = 'ACC001'"
        }
        return tool
    
    @pytest.fixture
    def meeting_prep(self, mock_llm, mock_crm_tool, mock_erp_tool):
        """Create meeting prep instance."""
        return MeetingPrepAgent(mock_llm, mock_crm_tool, mock_erp_tool)
    
    @pytest.mark.asyncio
    async def test_execute_valid_query(self, meeting_prep):
        """Test executing a valid meeting prep query."""
        result = await meeting_prep.execute("Prepare me for Acme Corp")
        
        assert result["success"] is True
        assert "company_name" in result
        assert "meeting_prep" in result
        assert "formatted_prep" in result
        assert result["company_name"] == "Acme Corp"
    
    @pytest.mark.asyncio
    async def test_execute_invalid_query(self, meeting_prep):
        """Test executing an invalid query."""
        result = await meeting_prep.execute("")
        
        assert result["success"] is False
        assert "error" in result
    
    @pytest.mark.asyncio
    async def test_execute_no_company_name(self, meeting_prep):
        """Test executing query without company name."""
        with patch('src.agents.meeting_prep.extract_company_from_query', return_value=None):
            result = await meeting_prep.execute("Prepare me for meeting")
            
            assert result["success"] is False
            assert "Could not identify company name" in result["error"]
    
    def test_get_system_prompt(self, meeting_prep):
        """Test getting system prompt."""
        prompt = meeting_prep.get_system_prompt()
        assert "meeting preparation" in prompt.lower()
        assert "talking points" in prompt.lower()


class TestCallSummarizerAgent:
    """Test cases for Call Summarizer agent."""
    
    @pytest.fixture
    def mock_llm(self):
        """Mock LLM instance."""
        llm = AsyncMock()
        response = MagicMock()
        response.content = '''{
            "account_name": "TechCorp",
            "summary": "Customer expressed satisfaction but pricing concerns",
            "key_points": ["Happy with software", "Concerned about pricing"],
            "decisions_made": ["Customer wants to renew"],
            "objections": ["Pricing too high"],
            "next_steps": ["Send pricing options by Friday"],
            "sentiment": "neutral",
            "suggested_followup_date": "Next week"
        }'''
        llm.ainvoke.return_value = response
        return llm
    
    @pytest.fixture
    def call_summarizer(self, mock_llm):
        """Create call summarizer instance."""
        return CallSummarizerAgent(mock_llm)
    
    @pytest.mark.asyncio
    async def test_execute_valid_transcript(self, call_summarizer):
        """Test executing a valid call transcript."""
        transcript = "Customer John from TechCorp said they are happy with our software"
        
        result = await call_summarizer.execute(transcript)
        
        assert result["success"] is True
        assert "summary" in result
        assert "formatted_summary" in result
        assert result["summary"]["account_name"] == "TechCorp"
    
    @pytest.mark.asyncio
    async def test_execute_invalid_transcript(self, call_summarizer):
        """Test executing an invalid transcript."""
        result = await call_summarizer.execute("")
        
        assert result["success"] is False
        assert "error" in result
    
    @pytest.mark.asyncio
    async def test_execute_parsing_error(self, call_summarizer):
        """Test handling of parsing errors."""
        # Mock LLM to return invalid JSON
        call_summarizer.llm.ainvoke.return_value.content = "Invalid JSON response"
        
        result = await call_summarizer.execute("Test transcript")
        
        assert result["success"] is True  # Should still succeed with fallback
        assert result["summary"]["account_name"] == "Unknown"
    
    def test_get_system_prompt(self, call_summarizer):
        """Test getting system prompt."""
        prompt = call_summarizer.get_system_prompt()
        assert "sales call note-taking" in prompt.lower()
        assert "structured" in prompt.lower()
    
    def test_validate_input(self, call_summarizer):
        """Test input validation."""
        assert call_summarizer.validate_input("Valid transcript") is True
        assert call_summarizer.validate_input("") is False
        assert call_summarizer.validate_input("   ") is False
        assert call_summarizer.validate_input(None) is False


if __name__ == "__main__":
    pytest.main([__file__])
