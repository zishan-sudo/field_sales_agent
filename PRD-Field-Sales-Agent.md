# Product Requirements Document (PRD)
## Voice-First Field Sales Agent - GitHub Portfolio Project

**Project Name**: Voice-First Field Sales Agent  
**Target Audience**: Acto GmbH Interview (Senior/Staff AI Engineer - Agentic Systems)  
**Timeline**: 5-7 days for MVP  
**Technology Stack**: Python 3.11+, LiveKit Agents, LangChain/LangGraph, OpenAI/Anthropic APIs, SQLite

---

## 1. Executive Summary

Build a production-style **voice-enabled agentic AI system** that demonstrates expertise in:
- Voice-first interfaces (ASR → LLM → TTS pipeline)
- Tool-using agents (CRM/ERP database queries via text-to-SQL)
- Agentic workflows (visit planning, meeting prep, call summarization)
- Memory and state management
- Real-world deployment patterns

This project directly mirrors Acto's core product: AI agents for field sales teams that reason over enterprise data and operate via voice modalities.

---

## 2. Problem Statement

Field sales representatives need AI assistance for:
1. **Planning daily visits** based on CRM/ERP data (churn risk, revenue potential, order history)
2. **Preparing for customer meetings** with context-aware talking points
3. **Capturing meeting notes** from voice conversations and syncing to CRM
4. **Querying customer data** using natural language while driving or in the field

Current solutions require manual data analysis, desktop access, and keyboard input - incompatible with mobile field work.

---

## 3. Success Criteria

### Technical Goals
- ✅ Voice-to-voice interaction with <2s latency (acceptable for demo)
- ✅ Accurate text-to-SQL generation (>85% correct queries on test set)
- ✅ Multi-turn dialogue with conversation memory
- ✅ Tool-calling agents that execute real SQL queries
- ✅ Production-ready code structure (tests, error handling, logging)

### Portfolio Goals
- ✅ Demonstrates all skills from Acto job description
- ✅ Clear README with architecture diagrams and demo video
- ✅ Runnable locally with simple setup (`docker-compose up` or `pip install + python main.py`)
- ✅ Explicitly maps features to Acto's tech stack and use cases

---

## 4. Product Scope

### 4.1 In Scope (MVP)

#### Core Features
1. **Voice Agent Interface** (LiveKit-based)
   - Voice input (ASR)
   - Voice output (TTS)
   - Real-time dialogue management
   - WebRTC-based room for demo

2. **Agentic Workflows**
   - **Visit Planner Agent**: Analyzes CRM/ERP data to recommend daily visit list
   - **Meeting Prep Agent**: Generates talking points for specific customer
   - **Call Summarizer Agent**: Converts voice transcript to CRM-style notes

3. **Tool-Using Agents**
   - **CRM Tool**: Text-to-SQL agent for customer queries
   - **ERP Tool**: Text-to-SQL agent for order/product queries
   - **Calendar Tool**: Mock scheduling tool
   - Natural language → SQL → execution → structured response

4. **Memory & State**
   - Vector store for long-term memory (Chroma or FAISS)
   - Session state tracker for multi-turn conversations
   - Context retrieval from past interactions

5. **Mock Data Layer**
   - SQLite database with realistic CRM schema (accounts, contacts, opportunities)
   - SQLite database with realistic ERP schema (orders, products, inventory)
   - Pre-populated with 50+ mock records

#### Supporting Features
- FastAPI endpoint for programmatic access
- CLI demo script for quick testing
- Unit tests for agents and tools
- Example Jupyter notebook showing workflows

### 4.2 Out of Scope (Future Enhancements)
- Real CRM/ERP integrations (Salesforce, SAP)
- Multi-agent orchestration (multiple specialized agents)
- Production deployment (cloud hosting, scaling)
- Advanced hallucination detection
- Multi-language support
- Mobile app interface

---

## 5. User Stories

### Story 1: Plan My Day (Voice)
**As a** field sales rep  
**I want to** ask "Plan my day" via voice  
**So that** I get a prioritized customer visit list while driving

**Acceptance Criteria:**
- Voice input: "Plan my day for today"
- Agent queries CRM (churn risk, last contact date) and ERP (revenue, margin)
- Agent returns ranked list with reasoning (spoken + text)
- Top 3-5 customers with specific visit rationale

### Story 2: Prepare for Meeting (Voice)
**As a** field sales rep  
**I want to** ask "Prepare me for meeting with Acme Corp"  
**So that** I get context-aware talking points before the meeting

**Acceptance Criteria:**
- Voice input: "Prepare me for Acme Corp"
- Agent retrieves account history, recent orders, outstanding opportunities
- Agent generates 3-5 talking points (risks, opportunities, product recommendations)
- Spoken briefing + text summary

### Story 3: Recap My Call (Voice)
**As a** field sales rep  
**I want to** speak my meeting notes and have them converted to CRM format  
**So that** I can update CRM hands-free after the meeting

**Acceptance Criteria:**
- Voice input: Mock transcript of sales call
- Agent extracts key points (decisions, objections, next steps, follow-up tasks)
- Agent generates CRM-style note in structured format
- Mock "save to CRM" tool call logged

### Story 4: Query Customer Data (Voice)
**As a** field sales rep  
**I want to** ask "Show me high-value customers at churn risk"  
**So that** I can prioritize outreach

**Acceptance Criteria:**
- Voice input: Natural language query about customers
- Agent converts to SQL query
- Agent executes query on CRM database
- Agent speaks results back (e.g., "I found 3 customers: Acme Corp, TechStart Inc...")

---

## 6. Technical Architecture

### 6.1 System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    User (Voice Input)                        │
└───────────────────┬─────────────────────────────────────────┘
                    │
                    ▼
┌─────────────────────────────────────────────────────────────┐
│              LiveKit Voice Agent Layer                       │
│  ┌──────────┐    ┌──────────┐    ┌──────────┐              │
│  │   ASR    │ -> │   LLM    │ -> │   TTS    │              │
│  │ (Deepgram│    │(GPT-4/   │    │(OpenAI/  │              │
│  │  /Whisper)│    │ Claude)  │    │ElevenLabs│              │
│  └──────────┘    └──────────┘    └──────────┘              │
└───────────────────┬─────────────────────────────────────────┘
                    │
                    ▼
┌─────────────────────────────────────────────────────────────┐
│              Agent Orchestration Layer                       │
│                   (LangGraph)                                │
│                                                              │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐        │
│  │Visit Planner│  │Meeting Prep │  │Call Summary │        │
│  │   Agent     │  │   Agent     │  │   Agent     │        │
│  └──────┬──────┘  └──────┬──────┘  └──────┬──────┘        │
│         │                 │                 │               │
│         └─────────────────┴─────────────────┘               │
│                           │                                 │
│                           ▼                                 │
│                  ┌────────────────┐                         │
│                  │  Tool Executor │                         │
│                  └────────┬───────┘                         │
│                           │                                 │
└───────────────────────────┼─────────────────────────────────┘
                            │
              ┌─────────────┼─────────────┐
              │             │             │
              ▼             ▼             ▼
      ┌──────────┐  ┌──────────┐  ┌──────────┐
      │ CRM Tool │  │ ERP Tool │  │Calendar  │
      │(Text-SQL)│  │(Text-SQL)│  │   Tool   │
      └────┬─────┘  └────┬─────┘  └──────────┘
           │             │
           ▼             ▼
      ┌─────────────────────────┐
      │   SQLite Databases      │
      │  - crm.db (accounts)    │
      │  - erp.db (orders)      │
      └─────────────────────────┘

      ┌─────────────────────────┐
      │   Memory Layer          │
      │  - Vector Store (Chroma)│
      │  - State Tracker        │
      └─────────────────────────┘
```

### 6.2 Tech Stack

**Voice Layer:**
- **LiveKit Agents**: Voice agent runtime
- **ASR**: Deepgram (or OpenAI Whisper for local)
- **TTS**: OpenAI TTS (or ElevenLabs)
- **Transport**: WebRTC via LiveKit

**Agent Framework:**
- **LangChain/LangGraph**: Agent orchestration
- **OpenAI GPT-4o** or **Anthropic Claude 3.5 Sonnet**: LLM for reasoning
- **LangChain SQL Agent**: Text-to-SQL conversion

**Tools & Data:**
- **SQLite**: Mock CRM/ERP databases
- **Chroma** or **FAISS**: Vector store for memory
- **SQLAlchemy**: Database ORM

**API Layer:**
- **FastAPI**: REST API for programmatic access
- **Pydantic**: Schema validation

**Development:**
- **Python 3.11+**
- **pytest**: Testing framework
- **docker-compose**: Local deployment
- **Jupyter**: Demo notebooks

---

## 7. Data Model

### 7.1 CRM Database Schema (crm.db)

```sql
-- Accounts table
CREATE TABLE accounts (
    account_id TEXT PRIMARY KEY,
    company_name TEXT NOT NULL,
    industry TEXT,
    annual_revenue REAL,
    employee_count INTEGER,
    region TEXT,
    churn_risk_score REAL,  -- 0.0 to 1.0
    last_contact_date DATE,
    account_status TEXT,  -- 'active', 'at_risk', 'inactive'
    assigned_rep TEXT
);

-- Contacts table
CREATE TABLE contacts (
    contact_id TEXT PRIMARY KEY,
    account_id TEXT,
    first_name TEXT,
    last_name TEXT,
    title TEXT,
    email TEXT,
    phone TEXT,
    decision_maker BOOLEAN,
    FOREIGN KEY (account_id) REFERENCES accounts(account_id)
);

-- Opportunities table
CREATE TABLE opportunities (
    opportunity_id TEXT PRIMARY KEY,
    account_id TEXT,
    opportunity_name TEXT,
    stage TEXT,  -- 'prospecting', 'qualification', 'proposal', 'negotiation', 'closed_won', 'closed_lost'
    amount REAL,
    probability REAL,
    close_date DATE,
    created_date DATE,
    FOREIGN KEY (account_id) REFERENCES accounts(account_id)
);

-- Sales notes table
CREATE TABLE sales_notes (
    note_id TEXT PRIMARY KEY,
    account_id TEXT,
    contact_id TEXT,
    note_date TIMESTAMP,
    note_type TEXT,  -- 'call', 'meeting', 'email', 'other'
    note_text TEXT,
    next_steps TEXT,
    FOREIGN KEY (account_id) REFERENCES accounts(account_id)
);
```

### 7.2 ERP Database Schema (erp.db)

```sql
-- Products table
CREATE TABLE products (
    product_id TEXT PRIMARY KEY,
    product_name TEXT NOT NULL,
    category TEXT,
    unit_price REAL,
    cost REAL,
    margin_percent REAL,
    stock_quantity INTEGER,
    reorder_point INTEGER
);

-- Orders table
CREATE TABLE orders (
    order_id TEXT PRIMARY KEY,
    account_id TEXT,  -- Links to CRM
    order_date DATE,
    ship_date DATE,
    total_amount REAL,
    status TEXT,  -- 'pending', 'shipped', 'delivered', 'cancelled'
    payment_status TEXT
);

-- Order line items
CREATE TABLE order_items (
    item_id TEXT PRIMARY KEY,
    order_id TEXT,
    product_id TEXT,
    quantity INTEGER,
    unit_price REAL,
    discount_percent REAL,
    line_total REAL,
    FOREIGN KEY (order_id) REFERENCES orders(order_id),
    FOREIGN KEY (product_id) REFERENCES products(product_id)
);
```

### 7.3 Sample Data Requirements

- **50+ accounts** across industries (tech, manufacturing, retail)
- Realistic churn risk scores (0.1 - 0.9)
- **100+ contacts** with decision maker flags
- **30+ opportunities** in various stages
- **200+ order records** with historical data
- **20+ products** with margin data

---

## 8. Agent Specifications

### 8.1 Visit Planner Agent

**Input:**
- User query: "Plan my day" or "Who should I visit today?"
- Date (default: today)
- Optional: Region filter

**Process:**
1. Query CRM for accounts with:
   - High churn risk (score > 0.6)
   - Last contact > 30 days ago
   - Active opportunities
2. Query ERP for:
   - High-value customers (revenue > threshold)
   - Recent order patterns
   - High-margin product opportunities
3. Rank customers by composite score:
   - Churn risk × revenue impact
   - Opportunity value
   - Days since last contact
4. Generate reasoning for top 5 customers

**Output:**
- Ranked list of 3-5 customers
- Visit rationale for each
- Estimated revenue impact
- Suggested talking points

**Tools Used:**
- CRM Text-to-SQL tool
- ERP Text-to-SQL tool

### 8.2 Meeting Prep Agent

**Input:**
- User query: "Prepare me for [Company Name]"
- Account identifier

**Process:**
1. Retrieve account profile (CRM)
2. Retrieve recent orders and purchase history (ERP)
3. Identify open opportunities
4. Check for outstanding issues from sales notes
5. Retrieve similar customer patterns from vector memory
6. Generate talking points:
   - Account health summary
   - Risks (churn signals, overdue payments)
   - Opportunities (upsell/cross-sell based on purchase patterns)
   - Product recommendations

**Output:**
- Account summary (company size, industry, relationship duration)
- 3-5 key talking points
- Recommended products/services
- Recent activity timeline

**Tools Used:**
- CRM Text-to-SQL tool
- ERP Text-to-SQL tool
- Vector memory retrieval

### 8.3 Call Summarizer Agent

**Input:**
- Voice transcript (from ASR) or text transcript
- Account context (optional)

**Process:**
1. Extract structured information:
   - Customer name/account
   - Key discussion points
   - Decisions made
   - Objections raised
   - Commitments/next steps
   - Follow-up tasks
2. Generate CRM-style note with sections
3. Extract action items with due dates
4. Optionally call mock "save to CRM" tool

**Output:**
- Structured meeting note
- Action items list
- Sentiment analysis (positive/neutral/negative)
- Suggested follow-up date

**Tools Used:**
- LLM extraction (structured output)
- Mock CRM API tool

---

## 9. Tool Specifications

### 9.1 CRM Text-to-SQL Tool

**Purpose:** Convert natural language queries about customers/contacts/opportunities into SQL

**Architecture:**
- **Schema Injection:** Include CRM schema in system prompt
- **Few-Shot Examples:** Provide 5-8 example NL → SQL pairs
- **Validation:** Check SQL syntax before execution
- **Safety:** Read-only queries only (SELECT statements)

**Example Interactions:**
```
User: "Show me customers at high churn risk"
SQL: SELECT company_name, churn_risk_score, last_contact_date 
     FROM accounts 
     WHERE churn_risk_score > 0.6 
     ORDER BY churn_risk_score DESC

User: "Find decision makers at Acme Corp"
SQL: SELECT first_name, last_name, title 
     FROM contacts 
     WHERE account_id = (SELECT account_id FROM accounts WHERE company_name LIKE '%Acme%') 
     AND decision_maker = 1
```

**Implementation:**
- Use LangChain `SQLDatabaseChain` or `create_sql_agent`
- Add SQL result interpreter (convert rows to natural language)

### 9.2 ERP Text-to-SQL Tool

**Purpose:** Query order history, product catalog, inventory

**Similar structure to CRM tool but with ERP schema**

**Example Interactions:**
```
User: "What products have highest margins?"
SQL: SELECT product_name, margin_percent 
     FROM products 
     ORDER BY margin_percent DESC 
     LIMIT 5

User: "Show recent orders for Acme Corp"
SQL: SELECT o.order_id, o.order_date, o.total_amount, o.status
     FROM orders o
     WHERE o.account_id = 'ACC123'
     ORDER BY o.order_date DESC
```

### 9.3 Calendar Tool (Mock)

**Purpose:** Check availability, suggest meeting times

**Implementation:**
- Simple function that returns mock calendar data
- Demonstrates tool integration without external dependencies

---

## 10. Voice Agent Workflow

### Example: "Plan My Day" Voice Interaction

```
[User speaks into LiveKit room]

User (voice): "Hey, can you plan my day for today?"

[ASR transcribes to text]

Agent (LLM reasoning):
1. Detects intent: visit planning
2. Calls Visit Planner Agent
3. Visit Planner Agent:
   - Calls CRM tool: "Find accounts with churn risk > 0.6"
   - Calls ERP tool: "Find high-value customers with recent orders"
   - Ranks results
4. Formats response

Agent (text response): "I've analyzed your accounts. Here are your top 3 visits for today:

1. TechStart Inc - High churn risk (0.78), $250K annual revenue, last contact 45 days ago. Focus on renewal discussion.

2. Acme Corp - Active opportunity worth $50K in negotiation stage. Decision maker available. Bring proposal for Enterprise Plan.

3. GlobalMfg LLC - Recent order increase (+30%), high margins. Cross-sell opportunity for Product X based on their purchase pattern."

[TTS converts to speech and plays in LiveKit room]
```

---

## 11. Deployment & Demo

### 11.1 Local Setup

**Prerequisites:**
- Python 3.11+
- Docker (for LiveKit server)
- OpenAI API key or Anthropic API key

**Setup Steps:**
```bash
# Clone repo
git clone https://github.com/yourusername/field-sales-agent
cd field-sales-agent

# Install dependencies
pip install -r requirements.txt

# Set environment variables
cp .env.example .env
# Edit .env with API keys

# Initialize databases
python scripts/init_databases.py

# Run LiveKit server (local)
docker-compose up -d livekit

# Start agent
python main.py
```

### 11.2 Demo Modes

**Mode 1: CLI Demo**
```bash
python demos/cli_demo.py
# Text-based interaction with agents
```

**Mode 2: Voice Demo**
```bash
python demos/voice_demo.py
# Opens LiveKit room, enables voice interaction
```

**Mode 3: API Demo**
```bash
# Start API server
uvicorn api.main:app --reload

# Test endpoints
curl -X POST http://localhost:8000/plan-day
```

**Mode 4: Jupyter Notebook**
```bash
jupyter notebook examples/demo_workflow.ipynb
# Interactive walkthrough of each agent
```

---

## 12. Testing Strategy

### 12.1 Unit Tests

- **Text-to-SQL accuracy:** Test suite with 20+ NL queries → expected SQL
- **Agent outputs:** Verify visit planner returns ranked list
- **Tool integration:** Mock tool calls and verify responses
- **Memory retrieval:** Test vector store queries

### 12.2 Integration Tests

- **End-to-end workflows:** Full "plan my day" interaction
- **Multi-turn conversations:** Test state persistence
- **Error handling:** Invalid queries, database errors

### 12.3 Quality Metrics

- **SQL correctness:** >85% match to expected queries
- **Response latency:** Voice interactions <2s end-to-end
- **Tool success rate:** >95% successful tool calls
- **Test coverage:** >70% code coverage

---

## 13. Documentation Requirements

### 13.1 README.md

Must include:
- Project overview with demo GIF/video
- Quick start guide (5 minutes to running)
- Architecture diagram
- Feature list mapped to Acto job description
- API documentation
- Contributing guidelines

### 13.2 Architecture Documentation

- System architecture diagram
- Agent workflow diagrams
- Database schema documentation
- Voice pipeline explanation

### 13.3 Code Documentation

- Docstrings for all functions/classes
- Type hints throughout
- Inline comments for complex logic
- Example usage in docstrings

---

## 14. Success Metrics (Portfolio Impact)

### Technical Demonstration

✅ **Agentic workflows:** Visit planning, meeting prep, call summarization  
✅ **Tool-using agents:** Text-to-SQL with CRM/ERP databases  
✅ **Voice-enabled agents:** ASR → LLM → TTS pipeline with LiveKit  
✅ **Memory & state:** Vector store + conversation history  
✅ **Production patterns:** FastAPI, tests, Docker, error handling  

### Alignment with Acto Job Description

| Job Requirement | Project Feature |
|----------------|-----------------|
| "Design & optimize agentic workflows" | Visit planner, meeting prep, call summarizer agents |
| "Build tool-using agents" | Text-to-SQL tools for CRM/ERP queries |
| "Develop voice agents" | LiveKit-based voice interface with ASR/TTS |
| "Integrate memory & state" | Chroma vector store + session state tracker |
| "Deploy in production" | FastAPI + Docker + tests |
| "Evaluate & improve" | SQL accuracy tests, agent performance metrics |
| "Translate product needs" | User stories → agent implementations |

---

## 15. Timeline & Milestones

### Day 1-2: Foundation
- [ ] Setup project structure
- [ ] Create SQLite databases with mock data
- [ ] Implement Text-to-SQL tools (CRM + ERP)
- [ ] Test SQL generation accuracy

### Day 3-4: Agents
- [ ] Build Visit Planner Agent
- [ ] Build Meeting Prep Agent
- [ ] Build Call Summarizer Agent
- [ ] Integrate vector memory
- [ ] Unit tests for agents

### Day 5-6: Voice Layer
- [ ] Setup LiveKit server
- [ ] Integrate ASR + TTS
- [ ] Connect agents to voice interface
- [ ] Test voice workflows
- [ ] Build CLI demo

### Day 7: Polish & Documentation
- [ ] Write comprehensive README
- [ ] Create demo video
- [ ] Add architecture diagrams
- [ ] Final testing
- [ ] Deploy to GitHub

---

## 16. Risks & Mitigations

| Risk | Impact | Mitigation |
|------|--------|-----------|
| LiveKit setup complexity | High | Use Docker Compose, provide clear setup guide |
| LLM API costs | Medium | Use GPT-4o-mini for development, cache responses |
| Text-to-SQL accuracy | High | Use few-shot examples, schema injection, test suite |
| Voice latency | Medium | Use streaming where possible, optimize prompts |
| Scope creep | High | Stick to MVP, document future enhancements clearly |

---

## 17. Future Enhancements (Post-Interview)

- Multi-agent orchestration (supervisor agent)
- Real CRM integration (Salesforce API)
- Advanced hallucination detection
- Multi-language support
- Mobile app interface
- Deployment to production (AWS/GCP)
- Advanced analytics dashboard

---

## Appendix: Key Resources

**LiveKit Documentation:**
- https://docs.livekit.io/agents/

**LangChain Text-to-SQL:**
- https://python.langchain.com/docs/use_cases/sql/

**Acto Company Research:**
- https://www.heyacto.com/en/
- https://www.youtube.com/watch?v=3PXzmRqihMM (Voice AI demo)

**Job Description:**
- https://acto.jobs.personio.com/job/2336908
