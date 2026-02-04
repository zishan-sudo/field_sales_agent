# Technical Specification Document
## Voice-First Field Sales Agent

**Version:** 1.0  
**Last Updated:** January 30, 2026  
**Target:** Windsurf / AI Coding Assistant Implementation Guide

---

## 1. Project Structure

```
field-sales-agent/
├── README.md                          # Main documentation
├── .env.example                       # Environment variables template
├── .gitignore                        # Git ignore rules
├── requirements.txt                  # Python dependencies
├── docker-compose.yml                # Local LiveKit + services
├── pyproject.toml                    # Project metadata (optional)
│
├── src/
│   ├── __init__.py
│   │
│   ├── agents/                       # Agentic workflows
│   │   ├── __init__.py
│   │   ├── base_agent.py            # Base agent class
│   │   ├── visit_planner.py         # Visit planning agent
│   │   ├── meeting_prep.py          # Meeting preparation agent
│   │   └── call_summarizer.py       # Call summarization agent
│   │
│   ├── tools/                        # Agent tools
│   │   ├── __init__.py
│   │   ├── base_tool.py             # Base tool interface
│   │   ├── crm_tool.py              # CRM text-to-SQL tool
│   │   ├── erp_tool.py              # ERP text-to-SQL tool
│   │   └── calendar_tool.py         # Mock calendar tool
│   │
│   ├── voice/                        # Voice interface layer
│   │   ├── __init__.py
│   │   ├── livekit_agent.py         # LiveKit agent wrapper
│   │   ├── asr_service.py           # ASR abstraction
│   │   ├── tts_service.py           # TTS abstraction
│   │   └── voice_orchestrator.py    # Voice workflow coordinator
│   │
│   ├── memory/                       # Memory & state management
│   │   ├── __init__.py
│   │   ├── vector_store.py          # Vector DB (Chroma/FAISS)
│   │   └── state_manager.py         # Conversation state tracker
│   │
│   ├── database/                     # Database layer
│   │   ├── __init__.py
│   │   ├── models.py                # SQLAlchemy models
│   │   ├── crm_schema.py            # CRM schema definition
│   │   ├── erp_schema.py            # ERP schema definition
│   │   └── seed_data.py             # Mock data generator
│   │
│   ├── api/                          # FastAPI endpoints
│   │   ├── __init__.py
│   │   ├── main.py                  # FastAPI app
│   │   ├── routes.py                # API routes
│   │   └── schemas.py               # Pydantic models
│   │
│   └── utils/                        # Utilities
│       ├── __init__.py
│       ├── config.py                # Configuration management
│       ├── logger.py                # Logging setup
│       └── validators.py            # Input validation
│
├── data/                             # Data storage
│   ├── crm.db                       # SQLite CRM database
│   ├── erp.db                       # SQLite ERP database
│   └── chroma/                      # Vector store data
│
├── tests/                            # Test suite
│   ├── __init__.py
│   ├── conftest.py                  # Pytest fixtures
│   ├── test_agents/
│   │   ├── test_visit_planner.py
│   │   ├── test_meeting_prep.py
│   │   └── test_call_summarizer.py
│   ├── test_tools/
│   │   ├── test_crm_tool.py
│   │   ├── test_erp_tool.py
│   │   └── test_sql_generation.py
│   └── test_voice/
│       └── test_voice_orchestrator.py
│
├── scripts/                          # Utility scripts
│   ├── init_databases.py            # Database initialization
│   ├── seed_mock_data.py            # Populate with realistic data
│   └── test_text_to_sql.py          # Test SQL generation
│
├── demos/                            # Demo applications
│   ├── cli_demo.py                  # Command-line demo
│   ├── voice_demo.py                # LiveKit voice demo
│   └── api_demo.sh                  # API curl examples
│
├── examples/                         # Example notebooks
│   └── demo_workflow.ipynb          # Jupyter walkthrough
│
└── docs/                             # Additional documentation
    ├── architecture.md              # Architecture diagrams
    ├── api_reference.md             # API documentation
    └── deployment.md                # Deployment guide
```

---

## 2. Dependencies (requirements.txt)

```txt
# Core Framework
python-dotenv==1.0.0
pydantic==2.5.3
pydantic-settings==2.1.0

# LLM & Agent Framework
langchain==0.1.4
langchain-community==0.0.16
langchain-openai==0.0.5
langchain-anthropic==0.1.1
langgraph==0.0.20

# Voice Framework
livekit==0.10.0
livekit-agents==0.8.0
livekit-plugins-openai==0.6.0
livekit-plugins-deepgram==0.6.0
# Alternative ASR/TTS
# openai-whisper==20231117
# elevenlabs==0.2.27

# Database
sqlalchemy==2.0.25
alembic==1.13.1

# Vector Store
chromadb==0.4.22
# Alternative: faiss-cpu==1.7.4

# API
fastapi==0.109.0
uvicorn[standard]==0.27.0
python-multipart==0.0.6

# Utilities
requests==2.31.0
aiohttp==3.9.1
python-dateutil==2.8.2
faker==22.0.0  # For generating mock data

# Testing
pytest==7.4.4
pytest-asyncio==0.23.3
pytest-cov==4.1.0
pytest-mock==3.12.0

# Development
black==24.1.1
ruff==0.1.14
mypy==1.8.0
```

---

## 3. Environment Variables (.env.example)

```bash
# LLM API Keys
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...

# LiveKit Configuration
LIVEKIT_URL=ws://localhost:7880
LIVEKIT_API_KEY=devkey
LIVEKIT_API_SECRET=secret

# Voice Services (optional)
DEEPGRAM_API_KEY=...
ELEVENLABS_API_KEY=...

# Database
CRM_DATABASE_URL=sqlite:///./data/crm.db
ERP_DATABASE_URL=sqlite:///./data/erp.db

# Vector Store
CHROMA_PERSIST_DIR=./data/chroma

# Application
LOG_LEVEL=INFO
ENVIRONMENT=development

# Model Configuration
DEFAULT_LLM_MODEL=gpt-4o-mini
TEXT_TO_SQL_MODEL=gpt-4o
TEMPERATURE=0.0
MAX_TOKENS=1000
```

---

## 4. Database Schemas

### 4.1 CRM Database (src/database/crm_schema.py)

```python
from sqlalchemy import Column, String, Float, Integer, Date, Boolean, ForeignKey, Text, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()

class Account(Base):
    __tablename__ = 'accounts'
    
    account_id = Column(String(50), primary_key=True)
    company_name = Column(String(255), nullable=False, index=True)
    industry = Column(String(100))
    annual_revenue = Column(Float)
    employee_count = Column(Integer)
    region = Column(String(100))
    churn_risk_score = Column(Float)  # 0.0 to 1.0
    last_contact_date = Column(Date)
    account_status = Column(String(50))  # 'active', 'at_risk', 'inactive'
    assigned_rep = Column(String(100))
    created_date = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    contacts = relationship("Contact", back_populates="account")
    opportunities = relationship("Opportunity", back_populates="account")
    notes = relationship("SalesNote", back_populates="account")

class Contact(Base):
    __tablename__ = 'contacts'
    
    contact_id = Column(String(50), primary_key=True)
    account_id = Column(String(50), ForeignKey('accounts.account_id'))
    first_name = Column(String(100))
    last_name = Column(String(100))
    title = Column(String(150))
    email = Column(String(255))
    phone = Column(String(50))
    decision_maker = Column(Boolean, default=False)
    
    # Relationships
    account = relationship("Account", back_populates="contacts")

class Opportunity(Base):
    __tablename__ = 'opportunities'
    
    opportunity_id = Column(String(50), primary_key=True)
    account_id = Column(String(50), ForeignKey('accounts.account_id'))
    opportunity_name = Column(String(255))
    stage = Column(String(50))  # 'prospecting', 'qualification', 'proposal', 'negotiation', 'closed_won', 'closed_lost'
    amount = Column(Float)
    probability = Column(Float)  # 0.0 to 1.0
    close_date = Column(Date)
    created_date = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    account = relationship("Account", back_populates="opportunities")

class SalesNote(Base):
    __tablename__ = 'sales_notes'
    
    note_id = Column(String(50), primary_key=True)
    account_id = Column(String(50), ForeignKey('accounts.account_id'))
    contact_id = Column(String(50), ForeignKey('contacts.contact_id'), nullable=True)
    note_date = Column(DateTime, default=datetime.utcnow)
    note_type = Column(String(50))  # 'call', 'meeting', 'email', 'other'
    note_text = Column(Text)
    next_steps = Column(Text, nullable=True)
    sentiment = Column(String(20))  # 'positive', 'neutral', 'negative'
    
    # Relationships
    account = relationship("Account", back_populates="notes")
```

### 4.2 ERP Database (src/database/erp_schema.py)

```python
from sqlalchemy import Column, String, Float, Integer, Date, ForeignKey, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()

class Product(Base):
    __tablename__ = 'products'
    
    product_id = Column(String(50), primary_key=True)
    product_name = Column(String(255), nullable=False)
    category = Column(String(100))
    unit_price = Column(Float)
    cost = Column(Float)
    margin_percent = Column(Float)
    stock_quantity = Column(Integer)
    reorder_point = Column(Integer)
    
    # Relationships
    order_items = relationship("OrderItem", back_populates="product")

class Order(Base):
    __tablename__ = 'orders'
    
    order_id = Column(String(50), primary_key=True)
    account_id = Column(String(50))  # Links to CRM accounts
    order_date = Column(Date)
    ship_date = Column(Date, nullable=True)
    total_amount = Column(Float)
    status = Column(String(50))  # 'pending', 'shipped', 'delivered', 'cancelled'
    payment_status = Column(String(50))  # 'pending', 'paid', 'overdue'
    created_date = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    items = relationship("OrderItem", back_populates="order")

class OrderItem(Base):
    __tablename__ = 'order_items'
    
    item_id = Column(String(50), primary_key=True)
    order_id = Column(String(50), ForeignKey('orders.order_id'))
    product_id = Column(String(50), ForeignKey('products.product_id'))
    quantity = Column(Integer)
    unit_price = Column(Float)
    discount_percent = Column(Float, default=0.0)
    line_total = Column(Float)
    
    # Relationships
    order = relationship("Order", back_populates="items")
    product = relationship("Product", back_populates="order_items")
```

---

## 5. Agent Implementation Specifications

### 5.1 Base Agent (src/agents/base_agent.py)

```python
from abc import ABC, abstractmethod
from typing import Dict, Any, List
from langchain.schema import BaseMessage

class BaseAgent(ABC):
    """Base class for all agents in the system."""
    
    def __init__(self, llm, tools: List[Any], memory=None):
        self.llm = llm
        self.tools = tools
        self.memory = memory
    
    @abstractmethod
    async def execute(self, query: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Execute the agent's main workflow.
        
        Args:
            query: User's natural language query
            context: Additional context (user_id, session_id, etc.)
        
        Returns:
            Dict with agent response and metadata
        """
        pass
    
    @abstractmethod
    def get_system_prompt(self) -> str:
        """Return the system prompt for this agent."""
        pass
    
    def format_response(self, data: Dict[str, Any]) -> str:
        """Format agent output for voice/text presentation."""
        pass
```

### 5.2 Visit Planner Agent (src/agents/visit_planner.py)

```python
from typing import Dict, Any
from .base_agent import BaseAgent
from langchain.agents import create_openai_functions_agent, AgentExecutor
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

class VisitPlannerAgent(BaseAgent):
    """Agent that plans daily customer visits based on CRM/ERP data."""
    
    def get_system_prompt(self) -> str:
        return """You are a field sales visit planning assistant. Your job is to analyze CRM and ERP data 
to recommend which customers a sales rep should visit today.

Consider these factors when ranking customers:
1. Churn risk score (higher = more urgent)
2. Revenue potential (annual revenue, opportunity value)
3. Days since last contact (longer = more urgent)
4. Active opportunities in pipeline
5. Recent order patterns (upsell/cross-sell opportunities)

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
        
        # Create agent prompt
        prompt = ChatPromptTemplate.from_messages([
            ("system", self.get_system_prompt()),
            ("human", "{input}"),
            MessagesPlaceholder(variable_name="agent_scratchpad"),
        ])
        
        # Create agent
        agent = create_openai_functions_agent(self.llm, self.tools, prompt)
        agent_executor = AgentExecutor(
            agent=agent,
            tools=self.tools,
            verbose=True,
            return_intermediate_steps=True
        )
        
        # Execute
        result = await agent_executor.ainvoke({
            "input": query or "Plan my visits for today based on high-risk, high-value accounts."
        })
        
        return {
            "recommendations": result["output"],
            "intermediate_steps": result["intermediate_steps"],
            "metadata": {
                "agent": "visit_planner",
                "query": query,
                "context": context
            }
        }
    
    def format_response(self, data: Dict[str, Any]) -> str:
        """Format visit recommendations for voice output."""
        # Convert structured data to natural spoken format
        return data["recommendations"]
```

### 5.3 Meeting Prep Agent (src/agents/meeting_prep.py)

```python
from typing import Dict, Any
from .base_agent import BaseAgent
from langchain.agents import create_openai_functions_agent, AgentExecutor
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

class MeetingPrepAgent(BaseAgent):
    """Agent that prepares talking points for customer meetings."""
    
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
Retrieve similar customer patterns from memory if available.
Be concise and actionable - the rep needs quick, practical insights."""

    async def execute(self, query: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Execute meeting preparation workflow.
        
        Steps:
        1. Extract account identifier from query
        2. Query CRM for account profile
        3. Query ERP for order history
        4. Retrieve similar accounts from vector memory
        5. Generate talking points
        """
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", self.get_system_prompt()),
            ("human", "{input}"),
            MessagesPlaceholder(variable_name="agent_scratchpad"),
        ])
        
        agent = create_openai_functions_agent(self.llm, self.tools, prompt)
        agent_executor = AgentExecutor(
            agent=agent,
            tools=self.tools,
            verbose=True,
            return_intermediate_steps=True
        )
        
        result = await agent_executor.ainvoke({"input": query})
        
        return {
            "preparation": result["output"],
            "intermediate_steps": result["intermediate_steps"],
            "metadata": {
                "agent": "meeting_prep",
                "query": query,
                "context": context
            }
        }
```

### 5.4 Call Summarizer Agent (src/agents/call_summarizer.py)

```python
from typing import Dict, Any
from .base_agent import BaseAgent
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser
from pydantic import BaseModel, Field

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
        
        parser = PydanticOutputParser(pydantic_object=CallSummary)
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", self.get_system_prompt()),
            ("human", "Summarize this sales call transcript:\n\n{transcript}\n\n{format_instructions}")
        ])
        
        chain = prompt | self.llm | parser
        
        result = chain.invoke({
            "transcript": query,
            "format_instructions": parser.get_format_instructions()
        })
        
        return {
            "summary": result.dict(),
            "metadata": {
                "agent": "call_summarizer",
                "context": context
            }
        }
```

---

## 6. Tool Implementation Specifications

### 6.1 CRM Text-to-SQL Tool (src/tools/crm_tool.py)

```python
from langchain.tools import Tool
from langchain_community.utilities import SQLDatabase
from langchain.chains import create_sql_query_chain
from langchain_community.tools.sql_database.tool import QuerySQLDataBaseTool
from langchain_core.prompts import PromptTemplate

class CRMTool:
    """Text-to-SQL tool for querying CRM database."""
    
    def __init__(self, db_path: str, llm):
        self.db = SQLDatabase.from_uri(f"sqlite:///{db_path}")
        self.llm = llm
        
        # Few-shot examples for better SQL generation
        self.examples = """
-- Example 1: Find high churn risk accounts
Question: Show me customers with high churn risk
SQL: SELECT company_name, churn_risk_score, last_contact_date, annual_revenue 
     FROM accounts 
     WHERE churn_risk_score > 0.6 
     ORDER BY churn_risk_score DESC
     LIMIT 10;

-- Example 2: Find decision makers at a company
Question: Who are the decision makers at Acme Corp?
SQL: SELECT c.first_name, c.last_name, c.title, c.email
     FROM contacts c
     JOIN accounts a ON c.account_id = a.account_id
     WHERE a.company_name LIKE '%Acme%' AND c.decision_maker = 1;

-- Example 3: Find accounts not contacted recently
Question: Which accounts haven't been contacted in 30+ days?
SQL: SELECT company_name, last_contact_date, 
            julianday('now') - julianday(last_contact_date) as days_since_contact,
            account_status
     FROM accounts
     WHERE julianday('now') - julianday(last_contact_date) > 30
     ORDER BY days_since_contact DESC;

-- Example 4: Find active opportunities
Question: Show me high-value opportunities in negotiation
SQL: SELECT o.opportunity_name, a.company_name, o.amount, o.probability, o.close_date
     FROM opportunities o
     JOIN accounts a ON o.account_id = a.account_id
     WHERE o.stage = 'negotiation' AND o.amount > 25000
     ORDER BY o.amount DESC;
"""
    
    def create_tool(self) -> Tool:
        """Create LangChain tool for CRM queries."""
        
        # SQL generation chain with few-shot examples
        query_chain = create_sql_query_chain(
            llm=self.llm,
            db=self.db,
            prompt=PromptTemplate.from_template(
                """Given an input question, create a syntactically correct SQLite query to run.
                
Database schema:
{table_info}

Few-shot examples:
{examples}

Question: {input}
SQL Query:"""
            ).partial(examples=self.examples)
        )
        
        # Query execution tool
        execute_query = QuerySQLDataBaseTool(db=self.db)
        
        def query_crm(question: str) -> str:
            """Query the CRM database using natural language."""
            try:
                # Generate SQL
                sql_query = query_chain.invoke({"question": question})
                
                # Execute query
                result = execute_query.invoke(sql_query)
                
                return f"Query: {sql_query}\n\nResults:\n{result}"
            except Exception as e:
                return f"Error querying CRM: {str(e)}"
        
        return Tool(
            name="query_crm_database",
            description="""Useful for querying the CRM database to get information about customers, contacts, 
opportunities, and sales notes. Input should be a natural language question about customer data.""",
            func=query_crm
        )
```

### 6.2 ERP Text-to-SQL Tool (src/tools/erp_tool.py)

```python
# Similar structure to CRM tool but with ERP schema and examples

class ERPTool:
    """Text-to-SQL tool for querying ERP database."""
    
    def __init__(self, db_path: str, llm):
        self.db = SQLDatabase.from_uri(f"sqlite:///{db_path}")
        self.llm = llm
        
        self.examples = """
-- Example 1: Find high-margin products
Question: What are our highest margin products?
SQL: SELECT product_name, margin_percent, unit_price
     FROM products
     ORDER BY margin_percent DESC
     LIMIT 5;

-- Example 2: Recent orders for account
Question: Show recent orders for account ACC001
SQL: SELECT o.order_id, o.order_date, o.total_amount, o.status
     FROM orders o
     WHERE o.account_id = 'ACC001'
     ORDER BY o.order_date DESC;

-- Example 3: Top selling products
Question: Which products are selling best this month?
SQL: SELECT p.product_name, SUM(oi.quantity) as total_sold, SUM(oi.line_total) as revenue
     FROM order_items oi
     JOIN orders o ON oi.order_id = o.order_id
     JOIN products p ON oi.product_id = p.product_id
     WHERE o.order_date >= date('now', 'start of month')
     GROUP BY p.product_id
     ORDER BY total_sold DESC
     LIMIT 10;
"""
    
    # Similar implementation as CRM tool
```

---

## 7. Voice Layer Specifications

### 7.1 LiveKit Agent (src/voice/livekit_agent.py)

```python
from livekit import rtc
from livekit.agents import AutoSubscribe, JobContext, WorkerOptions, cli, llm
from livekit.agents.voice_assistant import VoiceAssistant
from livekit.plugins import openai, deepgram
import logging

logger = logging.getLogger(__name__)

class FieldSalesVoiceAgent:
    """LiveKit-based voice agent for field sales."""
    
    def __init__(self, agents_dict, tools):
        """
        Args:
            agents_dict: Dictionary of agent name -> agent instance
            tools: List of LangChain tools
        """
        self.agents = agents_dict
        self.tools = tools
    
    async def entrypoint(self, ctx: JobContext):
        """Main entry point for LiveKit agent."""
        
        # Connect to room
        await ctx.connect(auto_subscribe=AutoSubscribe.AUDIO_ONLY)
        
        # Setup voice assistant
        assistant = VoiceAssistant(
            vad=rtc.VAD.DEFAULT,
            stt=deepgram.STT(),  # or openai.STT()
            llm=openai.LLM(model="gpt-4o"),
            tts=openai.TTS(voice="alloy"),
            chat_ctx=llm.ChatContext(
                messages=[
                    llm.ChatMessage(
                        role="system",
                        content=self._get_system_prompt()
                    )
                ]
            ),
            fnc_ctx=self._create_function_context()
        )
        
        # Start assistant
        assistant.start(ctx.room)
        
        # Handle session
        await self._handle_session(ctx, assistant)
    
    def _get_system_prompt(self) -> str:
        return """You are a voice assistant for field sales representatives. You help them:
- Plan their daily customer visits
- Prepare for meetings with specific customers  
- Capture and summarize sales call notes
- Query customer and order data

Be concise in your responses since this is voice interaction. Focus on actionable insights."""
    
    def _create_function_context(self):
        """Convert LangChain tools to LiveKit functions."""
        # Map tools to LiveKit function calling format
        # Implementation details...
        pass
    
    async def _handle_session(self, ctx: JobContext, assistant: VoiceAssistant):
        """Handle ongoing voice session."""
        # Session management logic
        pass
```

---

## 8. API Specifications

### 8.1 FastAPI Main App (src/api/main.py)

```python
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from .routes import router
from ..utils.config import get_settings

settings = get_settings()

app = FastAPI(
    title="Field Sales Agent API",
    description="Voice-enabled agentic AI for field sales",
    version="1.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routes
app.include_router(router)

@app.get("/")
async def root():
    return {"message": "Field Sales Agent API", "version": "1.0.0"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}
```

### 8.2 API Routes (src/api/routes.py)

```python
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, Dict, Any
import logging

router = APIRouter(prefix="/api/v1", tags=["agents"])

class VisitPlanRequest(BaseModel):
    date: Optional[str] = None
    region: Optional[str] = None
    rep_id: Optional[str] = None

class MeetingPrepRequest(BaseModel):
    company_name: str
    rep_id: Optional[str] = None

class CallSummaryRequest(BaseModel):
    transcript: str
    account_id: Optional[str] = None

@router.post("/plan-visits")
async def plan_visits(request: VisitPlanRequest) -> Dict[str, Any]:
    """Plan daily customer visits."""
    try:
        # Initialize visit planner agent
        # Execute agent
        # Return recommendations
        pass
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/prepare-meeting")
async def prepare_meeting(request: MeetingPrepRequest) -> Dict[str, Any]:
    """Prepare talking points for customer meeting."""
    try:
        # Initialize meeting prep agent
        # Execute agent
        # Return talking points
        pass
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/summarize-call")
async def summarize_call(request: CallSummaryRequest) -> Dict[str, Any]:
    """Summarize sales call transcript."""
    try:
        # Initialize call summarizer agent
        # Execute agent
        # Return structured summary
        pass
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
```

---

## 9. Testing Specifications

### 9.1 Text-to-SQL Test Cases (tests/test_tools/test_sql_generation.py)

```python
import pytest
from src.tools.crm_tool import CRMTool

@pytest.fixture
def crm_tool(test_db_path, llm):
    return CRMTool(test_db_path, llm)

# Test cases for CRM queries
CRM_TEST_CASES = [
    {
        "question": "Show me customers with churn risk above 0.7",
        "expected_tables": ["accounts"],
        "expected_conditions": ["churn_risk_score > 0.7"],
    },
    {
        "question": "Find all decision makers at TechCorp",
        "expected_tables": ["contacts", "accounts"],
        "expected_joins": True,
        "expected_conditions": ["decision_maker = 1", "company_name LIKE '%TechCorp%'"],
    },
    {
        "question": "What opportunities are in negotiation stage worth over $50k?",
        "expected_tables": ["opportunities"],
        "expected_conditions": ["stage = 'negotiation'", "amount > 50000"],
    },
    # Add 15+ more test cases...
]

@pytest.mark.parametrize("test_case", CRM_TEST_CASES)
def test_crm_sql_generation(crm_tool, test_case):
    """Test SQL generation accuracy."""
    result = crm_tool.query(test_case["question"])
    
    # Verify SQL correctness
    # Check if expected tables are queried
    # Check if expected conditions are present
    # Optionally: Execute and verify results
    pass
```

---

## 10. Mock Data Generation (scripts/seed_mock_data.py)

```python
from faker import Faker
import random
from datetime import datetime, timedelta
import uuid

fake = Faker()

def generate_accounts(n=50):
    """Generate mock account data."""
    industries = ['Technology', 'Manufacturing', 'Retail', 'Healthcare', 'Finance']
    statuses = ['active', 'at_risk', 'inactive']
    
    accounts = []
    for _ in range(n):
        account = {
            'account_id': f"ACC{str(uuid.uuid4())[:8].upper()}",
            'company_name': fake.company(),
            'industry': random.choice(industries),
            'annual_revenue': random.randint(50000, 5000000),
            'employee_count': random.randint(10, 1000),
            'region': fake.state(),
            'churn_risk_score': round(random.uniform(0.1, 0.95), 2),
            'last_contact_date': fake.date_between(start_date='-90d', end_date='today'),
            'account_status': random.choices(statuses, weights=[0.6, 0.3, 0.1])[0],
            'assigned_rep': fake.name()
        }
        accounts.append(account)
    
    return accounts

def generate_contacts(accounts, n_per_account=2):
    """Generate mock contacts linked to accounts."""
    contacts = []
    for account in accounts:
        for _ in range(random.randint(1, n_per_account)):
            contact = {
                'contact_id': f"CON{str(uuid.uuid4())[:8].upper()}",
                'account_id': account['account_id'],
                'first_name': fake.first_name(),
                'last_name': fake.last_name(),
                'title': fake.job(),
                'email': fake.email(),
                'phone': fake.phone_number(),
                'decision_maker': random.choice([True, False])
            }
            contacts.append(contact)
    return contacts

# Similar functions for opportunities, orders, products, etc.
```

---

## 11. Docker Compose (docker-compose.yml)

```yaml
version: '3.8'

services:
  livekit:
    image: livekit/livekit-server:latest
    command: --dev --node-ip=127.0.0.1
    ports:
      - "7880:7880"
      - "7881:7881"
      - "7882:7882/udp"
    environment:
      - LIVEKIT_KEYS=devkey: secret

  api:
    build: .
    ports:
      - "8000:8000"
    environment:
      - OPENAI_API_KEY=${OPENAI_API_KEY}
      - LIVEKIT_URL=ws://livekit:7880
      - LIVEKIT_API_KEY=devkey
      - LIVEKIT_API_SECRET=secret
    volumes:
      - ./data:/app/data
    depends_on:
      - livekit
    command: uvicorn src.api.main:app --host 0.0.0.0 --port 8000 --reload
```

---

## 12. Implementation Checklist for Windsurf

### Phase 1: Foundation (Day 1-2)
- [ ] Create project structure as specified
- [ ] Setup requirements.txt and install dependencies
- [ ] Create SQLAlchemy models (CRM + ERP schemas)
- [ ] Implement seed_mock_data.py with Faker
- [ ] Run database initialization script
- [ ] Verify databases created with realistic data

### Phase 2: Tools (Day 2-3)
- [ ] Implement CRMTool with text-to-SQL
- [ ] Implement ERPTool with text-to-SQL
- [ ] Add few-shot examples to both tools
- [ ] Create test cases for SQL generation
- [ ] Test SQL accuracy (target: >85% correct)

### Phase 3: Agents (Day 3-4)
- [ ] Implement BaseAgent abstract class
- [ ] Implement VisitPlannerAgent
- [ ] Implement MeetingPrepAgent
- [ ] Implement CallSummarizerAgent
- [ ] Wire agents with tools
- [ ] Test each agent with sample queries

### Phase 4: Voice Layer (Day 5-6)
- [ ] Setup LiveKit docker-compose
- [ ] Implement LiveKit agent wrapper
- [ ] Connect agents to voice interface
- [ ] Test ASR → Agent → TTS pipeline
- [ ] Add conversation state management

### Phase 5: API & Demos (Day 6-7)
- [ ] Implement FastAPI endpoints
- [ ] Create CLI demo script
- [ ] Create voice demo script
- [ ] Write Jupyter notebook walkthrough
- [ ] Add integration tests

### Phase 6: Documentation (Day 7)
- [ ] Write comprehensive README
- [ ] Add architecture diagrams
- [ ] Record demo video
- [ ] Document API endpoints
- [ ] Add inline code documentation

---

## 13. Success Validation

Before considering the project complete, verify:

✅ **Functional Requirements:**
- Voice interaction works end-to-end (speak → get response)
- All 3 agents execute successfully
- Text-to-SQL generates correct queries >85% of time
- API endpoints return valid responses

✅ **Code Quality:**
- All tests passing (unit + integration)
- Code follows Python best practices (type hints, docstrings)
- No critical security issues (SQL injection protected)
- Error handling implemented

✅ **Documentation:**
- README includes quick start guide
- Architecture clearly explained
- Demo video shows all features
- Code is well-commented

✅ **Portfolio Impact:**
- Explicitly maps to Acto job requirements
- Demonstrates production-ready patterns
- Shows deep understanding of agentic AI
- Voice integration is prominent

---

This specification provides everything needed for Windsurf (or any AI coding assistant) to implement the complete project. Each component is detailed with code structure, dependencies, and implementation guidelines.
