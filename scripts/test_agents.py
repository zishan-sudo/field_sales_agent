"""Test script for the core agents."""

import asyncio
from langchain_openai import ChatOpenAI

from src.agents.visit_planner import VisitPlannerAgent
from src.agents.meeting_prep import MeetingPrepAgent
from src.agents.call_summarizer import CallSummarizerAgent
from src.tools.crm_tool import CRMTool
from src.tools.erp_tool import ERPTool
from src.utils.config import get_settings
from src.utils.logger import get_logger

logger = get_logger(__name__)


async def test_visit_planner():
    """Test the Visit Planner agent."""
    print("\n=== Testing Visit Planner Agent ===")
    
    settings = get_settings()
    
    # Check if we have a valid API key
    if settings.openai_api_key == "sk-placeholder-key-for-testing":
        print("⚠️  Skipping Visit Planner test - no valid OpenAI API key")
        print("To test with real API, set OPENAI_API_KEY in .env")
        return
    
    llm = ChatOpenAI(
        model=settings.default_llm_model, 
        temperature=0.0,
        api_key=settings.openai_api_key
    )
    crm_tool = CRMTool("./data/crm.db", llm)
    erp_tool = ERPTool("./data/erp.db", llm)
    
    visit_planner = VisitPlannerAgent(llm, crm_tool, erp_tool)
    
    test_queries = [
        "Plan my day for today",
        "Who should I visit this week?",
        "Create a visit schedule for high-value accounts"
    ]
    
    for query in test_queries:
        print(f"\nQuery: {query}")
        result = await visit_planner.execute(query)
        
        if result["success"]:
            print(f"✅ Success")
            print(f"Plan: {result['formatted_plan'][:200]}...")
        else:
            print(f"❌ Error: {result['error']}")


async def test_meeting_prep():
    """Test the Meeting Prep agent."""
    print("\n=== Testing Meeting Prep Agent ===")
    
    settings = get_settings()
    
    # Check if we have a valid API key
    if settings.openai_api_key == "sk-placeholder-key-for-testing":
        print("⚠️  Skipping Meeting Prep test - no valid OpenAI API key")
        print("To test with real API, set OPENAI_API_KEY in .env")
        return
    
    llm = ChatOpenAI(
        model=settings.default_llm_model, 
        temperature=0.0,
        api_key=settings.openai_api_key
    )
    crm_tool = CRMTool("./data/crm.db", llm)
    erp_tool = ERPTool("./data/erp.db", llm)
    
    meeting_prep = MeetingPrepAgent(llm, crm_tool, erp_tool)
    
    test_queries = [
        "Prepare me for Acme Corp",
        "Get me ready for meeting with TechStart Inc",
        "What should I discuss with Randolph Cox?"
    ]
    
    for query in test_queries:
        print(f"\nQuery: {query}")
        result = await meeting_prep.execute(query)
        
        if result["success"]:
            print(f"✅ Success")
            print(f"Company: {result['company_name']}")
            print(f"Prep: {result['formatted_prep'][:200]}...")
        else:
            print(f"❌ Error: {result['error']}")


async def test_call_summarizer():
    """Test the Call Summarizer agent."""
    print("\n=== Testing Call Summarizer Agent ===")
    
    settings = get_settings()
    
    # Check if we have a valid API key
    if settings.openai_api_key == "sk-placeholder-key-for-testing":
        print("⚠️  Skipping Call Summarizer test - no valid OpenAI API key")
        print("To test with real API, set OPENAI_API_KEY in .env")
        return
    
    llm = ChatOpenAI(
        model=settings.default_llm_model, 
        temperature=0.0,
        api_key=settings.openai_api_key
    )
    call_summarizer = CallSummarizerAgent(llm)
    
    test_transcripts = [
        """Just finished a call with John from TechCorp. He mentioned they're happy with our software but 
        concerned about the pricing. They want to renew their contract but need a 10% discount. 
        I promised to get back to them by Friday with options. They also asked about our new AI features.""",
        
        """Had a meeting with Sarah at Acme Inc. She said their current solution is too slow and they're 
        looking for alternatives. They have a budget of $50,000 and need to make a decision by end of month. 
        I should send them a demo and pricing comparison."""
    ]
    
    for i, transcript in enumerate(test_transcripts, 1):
        print(f"\nTest {i}:")
        result = await call_summarizer.execute(transcript)
        
        if result["success"]:
            print(f"✅ Success")
            summary = result["summary"]
            print(f"Account: {summary['account_name']}")
            print(f"Sentiment: {summary['sentiment']}")
            print(f"Summary: {summary['summary']}")
            print(f"Next steps: {summary['next_steps']}")
        else:
            print(f"❌ Error: {result['error']}")


async def main():
    """Main test function."""
    print("Testing Field Sales Agent Core Agents")
    print("=" * 50)
    
    try:
        # Test Visit Planner
        await test_visit_planner()
        
        # Test Meeting Prep
        await test_meeting_prep()
        
        # Test Call Summarizer
        await test_call_summarizer()
        
        print("\n" + "=" * 50)
        print("All agent tests completed!")
        
    except Exception as e:
        logger.error(f"Error in agent testing: {e}")
        print(f"\n❌ Test failed: {e}")


if __name__ == "__main__":
    asyncio.run(main())
