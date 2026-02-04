"""Test script for CRM and ERP tools."""

import asyncio
from langchain_openai import ChatOpenAI

from src.tools.crm_tool import CRMTool
from src.tools.erp_tool import ERPTool
from src.tools.calendar_tool import CalendarTool
from src.utils.config import get_settings
from src.utils.logger import get_logger

logger = get_logger(__name__)


async def test_crm_tool():
    """Test the CRM tool with sample queries."""
    print("\n=== Testing CRM Tool ===")
    
    settings = get_settings()
    
    # Check if we have a valid API key
    if settings.openai_api_key == "sk-placeholder-key-for-testing":
        print("⚠️  Skipping CRM tool test - no valid OpenAI API key")
        print("To test with real API, set OPENAI_API_KEY in .env")
        return
    
    llm = ChatOpenAI(
        model=settings.text_to_sql_model, 
        temperature=0.0,
        api_key=settings.openai_api_key
    )
    crm_tool = CRMTool("./data/crm.db", llm)
    
    test_queries = [
        "Show me customers with high churn risk",
        "Find decision makers at technology companies",
        "Which accounts haven't been contacted in 30+ days?",
        "Show me high-value opportunities in negotiation"
    ]
    
    for query in test_queries:
        print(f"\nQuery: {query}")
        result = await crm_tool.execute(query)
        
        if result["success"]:
            print(f"✅ Success")
            print(f"SQL: {result['sql']}")
            print(f"Result: {result['formatted_result']}")
        else:
            print(f"❌ Error: {result['error']}")


async def test_erp_tool():
    """Test the ERP tool with sample queries."""
    print("\n=== Testing ERP Tool ===")
    
    settings = get_settings()
    
    # Check if we have a valid API key
    if settings.openai_api_key == "sk-placeholder-key-for-testing":
        print("⚠️  Skipping ERP tool test - no valid OpenAI API key")
        print("To test with real API, set OPENAI_API_KEY in .env")
        return
    
    llm = ChatOpenAI(
        model=settings.text_to_sql_model, 
        temperature=0.0,
        api_key=settings.openai_api_key
    )
    erp_tool = ERPTool("./data/erp.db", llm)
    
    test_queries = [
        "What are our highest margin products?",
        "Show recent orders over $10,000",
        "Which products need to be reordered?",
        "How many orders are in each status?"
    ]
    
    for query in test_queries:
        print(f"\nQuery: {query}")
        result = await erp_tool.execute(query)
        
        if result["success"]:
            print(f"✅ Success")
            print(f"SQL: {result['sql']}")
            print(f"Result: {result['formatted_result']}")
        else:
            print(f"❌ Error: {result['error']}")


async def test_calendar_tool():
    """Test the calendar tool."""
    print("\n=== Testing Calendar Tool ===")
    
    calendar_tool = CalendarTool()
    
    test_queries = [
        "What's my availability tomorrow?",
        "Schedule a meeting for next week",
        "What's on my schedule today?",
        "When am I free for a client call?"
    ]
    
    for query in test_queries:
        print(f"\nQuery: {query}")
        result = await calendar_tool.execute(query)
        
        if result["success"]:
            print(f"✅ Success")
            print(f"Result: {result['result']}")
        else:
            print(f"❌ Error: {result['error']}")


async def main():
    """Main test function."""
    print("Testing Field Sales Agent Tools")
    print("=" * 50)
    
    try:
        # Test CRM tool
        await test_crm_tool()
        
        # Test ERP tool
        await test_erp_tool()
        
        # Test calendar tool
        await test_calendar_tool()
        
        print("\n" + "=" * 50)
        print("All tests completed!")
        
    except Exception as e:
        logger.error(f"Error in testing: {e}")
        print(f"\n❌ Test failed: {e}")


if __name__ == "__main__":
    asyncio.run(main())
