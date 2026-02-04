"""CLI demo for the field sales agent."""

import asyncio
import sys
from typing import Optional

from langchain_openai import ChatOpenAI

from src.agents.visit_planner import VisitPlannerAgent
from src.agents.meeting_prep import MeetingPrepAgent
from src.agents.call_summarizer import CallSummarizerAgent
from src.tools.crm_tool import CRMTool
from src.tools.erp_tool import ERPTool
from src.utils.config import get_settings
from src.utils.logger import get_logger

logger = get_logger(__name__)


class FieldSalesCLIDemo:
    """CLI demo interface for the field sales agent."""
    
    def __init__(self):
        self.settings = get_settings()
        self.llm = None
        self.agents = {}
        self.tools = {}
    
    async def initialize(self):
        """Initialize all components."""
        print("🚀 Initializing Field Sales Agent CLI Demo...")
        
        # Initialize LLM
        self.llm = ChatOpenAI(
            model=self.settings.default_llm_model,
            temperature=0.0,
            api_key=self.settings.openai_api_key
        )
        
        # Initialize tools
        self.tools["crm"] = CRMTool("./data/crm.db", self.llm)
        self.tools["erp"] = ERPTool("./data/erp.db", self.llm)
        
        # Initialize agents
        self.agents["visit_planner"] = VisitPlannerAgent(self.llm, self.tools["crm"], self.tools["erp"])
        self.agents["meeting_prep"] = MeetingPrepAgent(self.llm, self.tools["crm"], self.tools["erp"])
        self.agents["call_summarizer"] = CallSummarizerAgent(self.llm)
        
        print("✅ Ready! Type 'help' for commands or 'quit' to exit.")
    
    def print_help(self):
        """Print help information."""
        print("\n📋 Available Commands:")
        print("  plan [date]           - Plan visits for today or specific date")
        print("  prep <company>        - Prepare for meeting with company")
        print("  summarize <text>     - Summarize call transcript")
        print("  query <tool> <text>  - Query CRM or ERP database")
        print("  stats                - Show database statistics")
        print("  help                 - Show this help")
        print("  quit                 - Exit demo")
        print("\n📝 Examples:")
        print("  plan")
        print("  prep Acme Corp")
        print("  summarize Customer said they want to renew")
        print("  query crm Show high churn risk accounts")
        print("  query erp What are our top products?")
    
    async def handle_plan(self, date: Optional[str] = None):
        """Handle visit planning command."""
        query = "Plan my visits for today"
        if date:
            query = f"Plan my visits for {date}"
        
        print(f"\n🗓️  Planning visits...")
        result = await self.agents["visit_planner"].execute(query)
        
        if result["success"]:
            print("\n📋 Visit Plan:")
            print(result["formatted_plan"])
        else:
            print(f"❌ Error: {result['error']}")
    
    async def handle_prep(self, company: str):
        """Handle meeting preparation command."""
        query = f"Prepare me for {company}"
        
        print(f"\n📝 Preparing for meeting with {company}...")
        result = await self.agents["meeting_prep"].execute(query)
        
        if result["success"]:
            print(f"\n📋 Meeting Prep for {result['company_name']}:")
            print(result["formatted_prep"])
        else:
            print(f"❌ Error: {result['error']}")
    
    async def handle_summarize(self, transcript: str):
        """Handle call summarization command."""
        print(f"\n📞 Summarizing call...")
        result = await self.agents["call_summarizer"].execute(transcript)
        
        if result["success"]:
            print("\n📋 Call Summary:")
            print(result["formatted_summary"])
        else:
            print(f"❌ Error: {result['error']}")
    
    async def handle_query(self, tool: str, query: str):
        """Handle database query command."""
        if tool.lower() not in ["crm", "erp"]:
            print("❌ Tool must be 'crm' or 'erp'")
            return
        
        tool_obj = self.tools[tool.lower()]
        print(f"\n🔍 Querying {tool.upper()} database...")
        result = await tool_obj.execute(query)
        
        if result["success"]:
            print(f"\n📋 Results:")
            print(result["formatted_result"])
            print(f"\n💾 SQL: {result['sql']}")
        else:
            print(f"❌ Error: {result['error']}")
    
    async def handle_stats(self):
        """Handle database statistics command."""
        print("\n📊 Database Statistics:")
        
        # CRM stats
        crm_result = await self.tools["crm"].execute("SELECT COUNT(*) as total_accounts FROM accounts")
        print(f"  CRM: {crm_result.get('result', '0')} accounts")
        
        # ERP stats
        erp_result = await self.tools["erp"].execute("SELECT COUNT(*) as total_products FROM products")
        print(f"  ERP: {erp_result.get('result', '0')} products")
    
    async def run(self):
        """Run the CLI demo."""
        await self.initialize()
        
        while True:
            try:
                # Get user input
                command = input("\n> ").strip()
                
                if not command:
                    continue
                
                parts = command.split(maxsplit=2)
                cmd = parts[0].lower()
                
                if cmd == "quit" or cmd == "exit":
                    print("\n👋 Goodbye!")
                    break
                elif cmd == "help":
                    self.print_help()
                elif cmd == "plan":
                    date = parts[1] if len(parts) > 1 else None
                    await self.handle_plan(date)
                elif cmd == "prep":
                    if len(parts) < 2:
                        print("❌ Usage: prep <company_name>")
                        continue
                    await self.handle_prep(" ".join(parts[1:]))
                elif cmd == "summarize":
                    if len(parts) < 2:
                        print("❌ Usage: summarize <transcript>")
                        continue
                    await self.handle_summarize(" ".join(parts[1:]))
                elif cmd == "query":
                    if len(parts) < 3:
                        print("❌ Usage: query <tool> <query>")
                        continue
                    await self.handle_query(parts[1], " ".join(parts[2:]))
                elif cmd == "stats":
                    await self.handle_stats()
                else:
                    print(f"❌ Unknown command: {cmd}")
                    print("Type 'help' for available commands")
                    
            except KeyboardInterrupt:
                print("\n👋 Goodbye!")
                break
            except Exception as e:
                logger.error(f"Error in CLI: {e}")
                print(f"❌ Error: {e}")


async def main():
    """Main CLI demo function."""
    demo = FieldSalesCLIDemo()
    await demo.run()


if __name__ == "__main__":
    asyncio.run(main())
