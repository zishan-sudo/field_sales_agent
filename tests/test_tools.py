"""Unit tests for CRM and ERP tools."""

import pytest
import asyncio
from unittest.mock import AsyncMock, MagicMock, patch

from src.tools.crm_tool import CRMTool
from src.tools.erp_tool import ERPTool
from src.tools.calendar_tool import CalendarTool


class TestCRMTool:
    """Test cases for CRM tool."""
    
    @pytest.fixture
    def mock_llm(self):
        """Mock LLM instance."""
        llm = AsyncMock()
        response = MagicMock()
        response.content = "SELECT account_id, company_name FROM accounts LIMIT 10;"
        llm.ainvoke.return_value = response
        return llm
    
    @pytest.fixture
    def crm_tool(self, mock_llm):
        """Create CRM tool instance."""
        return CRMTool("./data/crm.db", mock_llm)
    
    @pytest.mark.asyncio
    async def test_execute_valid_query(self, crm_tool):
        """Test executing a valid query."""
        with patch.object(crm_tool, 'execute_query') as mock_execute:
            mock_execute.return_value = "[('ACC001', 'Test Company')]"
            
            result = await crm_tool.execute("Show me all accounts")
            
            assert result["success"] is True
            assert "query" in result
            assert "sql" in result
            assert "result" in result
    
    @pytest.mark.asyncio
    async def test_execute_invalid_query(self, crm_tool):
        """Test executing an invalid query."""
        result = await crm_tool.execute("")
        
        assert result["success"] is False
        assert "error" in result
    
    @pytest.mark.asyncio
    async def test_sql_injection_prevention(self, crm_tool):
        """Test SQL injection prevention."""
        malicious_query = "DROP TABLE accounts;"
        
        with patch.object(crm_tool, 'execute_query') as mock_execute:
            mock_execute.return_value = "[('ACC001', 'Test Company')]"
            
            result = await crm_tool.execute(malicious_query)
            
            # Should fail because DROP is not allowed
            assert result["success"] is False
            assert "Only SELECT queries are allowed" in result["error"]
    
    def test_validate_query(self, crm_tool):
        """Test query validation."""
        assert crm_tool.validate_query("Show me accounts") is True
        assert crm_tool.validate_query("") is False
        assert crm_tool.validate_query("   ") is False
        assert crm_tool.validate_query(None) is False


class TestERPTool:
    """Test cases for ERP tool."""
    
    @pytest.fixture
    def mock_llm(self):
        """Mock LLM instance."""
        llm = AsyncMock()
        response = MagicMock()
        response.content = "SELECT product_id, product_name FROM products LIMIT 10;"
        llm.ainvoke.return_value = response
        return llm
    
    @pytest.fixture
    def erp_tool(self, mock_llm):
        """Create ERP tool instance."""
        return ERPTool("./data/erp.db", mock_llm)
    
    @pytest.mark.asyncio
    async def test_execute_valid_query(self, erp_tool):
        """Test executing a valid query."""
        with patch.object(erp_tool, 'execute_query') as mock_execute:
            mock_execute.return_value = "[('PROD001', 'Test Product')]"
            
            result = await erp_tool.execute("Show me all products")
            
            assert result["success"] is True
            assert "query" in result
            assert "sql" in result
            assert "result" in result
    
    @pytest.mark.asyncio
    async def test_execute_invalid_query(self, erp_tool):
        """Test executing an invalid query."""
        result = await erp_tool.execute("")
        
        assert result["success"] is False
        assert "error" in result
    
    def test_validate_query(self, erp_tool):
        """Test query validation."""
        assert erp_tool.validate_query("Show me products") is True
        assert erp_tool.validate_query("") is False
        assert erp_tool.validate_query("   ") is False
        assert erp_tool.validate_query(None) is False


class TestCalendarTool:
    """Test cases for Calendar tool."""
    
    @pytest.fixture
    def calendar_tool(self):
        """Create calendar tool instance."""
        return CalendarTool()
    
    @pytest.mark.asyncio
    async def test_check_availability(self, calendar_tool):
        """Test availability checking."""
        result = await calendar_tool.execute("What's my availability tomorrow?")
        
        assert result["success"] is True
        assert "result" in result
        assert "tomorrow" in result["result"].lower()
    
    @pytest.mark.asyncio
    async def test_schedule_meeting(self, calendar_tool):
        """Test meeting scheduling."""
        result = await calendar_tool.execute("Schedule a meeting for next week")
        
        assert result["success"] is True
        assert "result" in result
        assert "available" in result["result"].lower()
    
    @pytest.mark.asyncio
    async def test_get_schedule(self, calendar_tool):
        """Test getting schedule."""
        result = await calendar_tool.execute("What's on my schedule today?")
        
        assert result["success"] is True
        assert "result" in result
    
    def test_validate_query(self, calendar_tool):
        """Test query validation."""
        assert calendar_tool.validate_query("Check my calendar") is True
        assert calendar_tool.validate_query("") is False
        assert calendar_tool.validate_query("   ") is False
        assert calendar_tool.validate_query(None) is False


if __name__ == "__main__":
    pytest.main([__file__])
