# Feature List & Implementation Guide
## Voice-First Field Sales Agent - For Windsurf AI Assistant

**Document Purpose:** Complete feature breakdown with implementation priorities and technical guidance for AI coding assistants

---

## Feature Breakdown by Priority

### 🔴 P0: Core MVP Features (Must Have - Week 1)

#### Feature 1: Mock Database Layer
**Description:** SQLite databases with realistic CRM and ERP data

**Implementation Steps:**
1. Create `src/database/crm_schema.py` with SQLAlchemy models:
   - `Account` model (50+ records)
   - `Contact` model (100+ records)
   - `Opportunity` model (30+ records)
   - `SalesNote` model (50+ records)

2. Create `src/database/erp_schema.py` with models:
   - `Product` model (20+ products)
   - `Order` model (200+ orders)
   - `OrderItem` model (400+ line items)

3. Create `scripts/seed_mock_data.py`:
   - Use Faker library for realistic data
   - Generate accounts across 5 industries
   - Assign realistic churn scores (0.1-0.95)
   - Create order history spanning 12 months
   - Link CRM accounts to ERP orders via `account_id`

**Acceptance Criteria:**
- [x] Two SQLite databases created (`crm.db`, `erp.db`)
- [x] Data is realistic and interconnected
- [x] Can query via SQLAlchemy ORM
- [x] Seed script is idempotent (can run multiple times)

**Files to Create:**
- `src/database/crm_schema.py`
- `src/database/erp_schema.py`
- `src/database/models.py`
- `scripts/init_databases.py`
- `scripts/seed_mock_data.py`

---

#### Feature 2: CRM Text-to-SQL Tool
**Description:** Natural language to SQL converter for CRM database

**Implementation Steps:**
1. Create `src/tools/crm_tool.py`:
   - Initialize `SQLDatabase` from LangChain
   - Create `create_sql_query_chain` with few-shot examples
   - Add schema injection in prompt
   - Implement query validation (read-only, no DROP/DELETE)
   - Add SQL result interpreter

2. Add 8-10 few-shot examples:
   ```
   Q: "Show me high churn risk customers"
   SQL: SELECT company_name, churn_risk_score FROM accounts WHERE churn_risk_score > 0.6
   
   Q: "Find decision makers at Acme Corp"
   SQL: SELECT c.first_name, c.last_name FROM contacts c JOIN accounts a ON c.account_id = a.account_id WHERE a.company_name LIKE '%Acme%' AND c.decision_maker = 1
   ```

3. Create test suite (`tests/test_tools/test_crm_tool.py`):
   - 20+ test queries with expected SQL patterns
   - Verify table selection
   - Verify JOIN conditions
   - Verify WHERE clauses

**Acceptance Criteria:**
- [x] Converts natural language to valid SQLite SQL
- [x] Achieves >85% accuracy on test suite
- [x] Handles JOINs correctly
- [x] Prevents SQL injection
- [x] Returns human-readable results

**Files to Create:**
- `src/tools/base_tool.py`
- `src/tools/crm_tool.py`
- `tests/test_tools/test_crm_tool.py`
- `tests/test_tools/test_sql_generation.py`

---

#### Feature 3: ERP Text-to-SQL Tool
**Description:** Natural language to SQL converter for ERP database

**Implementation Steps:**
1. Similar structure to CRM tool
2. ERP-specific few-shot examples:
   ```
   Q: "What are our highest margin products?"
   SQL: SELECT product_name, margin_percent FROM products ORDER BY margin_percent DESC LIMIT 5
   
   Q: "Show recent orders for account ACC001"
   SQL: SELECT order_id, order_date, total_amount FROM orders WHERE account_id = 'ACC001' ORDER BY order_date DESC
   ```

**Acceptance Criteria:**
- [x] Same quality standards as CRM tool
- [x] Handles product/order queries
- [x] Correctly aggregates order data
- [x] >85% test accuracy

**Files to Create:**
- `src/tools/erp_tool.py`
- `tests/test_tools/test_erp_tool.py`

---

#### Feature 4: Visit Planner Agent
**Description:** Agentic workflow that recommends daily customer visits

**Implementation Steps:**
1. Create `src/agents/base_agent.py`:
   - Abstract base class with `execute()` method
   - Common utilities (prompt formatting, response parsing)

2. Create `src/agents/visit_planner.py`:
   - Implement system prompt (see Technical Spec)
   - Use `create_openai_functions_agent` from LangChain
   - Provide CRM and ERP tools
   - Ranking logic in prompt:
     * Churn risk score (weight: 0.4)
     * Revenue potential (weight: 0.3)
     * Days since last contact (weight: 0.2)
     * Active opportunities (weight: 0.1)

3. Create workflow:
   ```
   User: "Plan my day"
   → Agent calls CRM tool: "Find accounts with churn risk > 0.6"
   → Agent calls ERP tool: "Find high-value recent orders"
   → Agent ranks customers
   → Agent formats response with 3-5 recommendations
   ```

**Acceptance Criteria:**
- [x] Returns 3-5 ranked customer recommendations
- [x] Includes specific visit rationale for each
- [x] Calls both CRM and ERP tools
- [x] Response is voice-friendly (concise, actionable)

**Files to Create:**
- `src/agents/base_agent.py`
- `src/agents/visit_planner.py`
- `tests/test_agents/test_visit_planner.py`

---

#### Feature 5: Meeting Prep Agent
**Description:** Generates context-aware talking points for customer meetings

**Implementation Steps:**
1. Create `src/agents/meeting_prep.py`
2. System prompt focuses on:
   - Account overview
   - Recent activity (orders, interactions)
   - Risk factors
   - Opportunities
   - 3-5 specific talking points

3. Tool calling sequence:
   ```
   User: "Prepare me for Acme Corp"
   → Extract company identifier
   → Call CRM: Get account profile, opportunities, recent notes
   → Call ERP: Get order history, product purchases
   → (Optional) Call vector memory: Similar customer patterns
   → Generate structured talking points
   ```

**Acceptance Criteria:**
- [x] Returns account overview + talking points
- [x] Identifies risks and opportunities
- [x] Suggests products based on purchase patterns
- [x] Response fits in <30 second voice summary

**Files to Create:**
- `src/agents/meeting_prep.py`
- `tests/test_agents/test_meeting_prep.py`

---

#### Feature 6: Call Summarizer Agent
**Description:** Converts voice transcripts to CRM-style notes

**Implementation Steps:**
1. Create `src/agents/call_summarizer.py`
2. Use Pydantic structured output:
   ```python
   class CallSummary(BaseModel):
       account_name: str
       summary: str
       key_points: list[str]
       decisions_made: list[str]
       objections: list[str]
       next_steps: list[str]
       sentiment: str
       suggested_followup_date: str
   ```

3. Workflow:
   ```
   Input: Call transcript (text from ASR)
   → LLM extracts structured information
   → Format as CRM note
   → Optionally mock "save to CRM" API call
   ```

**Acceptance Criteria:**
- [x] Produces structured output (Pydantic model)
- [x] Extracts all required fields
- [x] Doesn't hallucinate information
- [x] Sentiment analysis is accurate
- [x] Next steps have clear ownership

**Files to Create:**
- `src/agents/call_summarizer.py`
- `tests/test_agents/test_call_summarizer.py`

---

### 🟡 P1: Voice Integration (Must Have - Week 1)

#### Feature 7: LiveKit Voice Agent
**Description:** Voice-first interface using LiveKit Agents framework

**Implementation Steps:**
1. Setup `docker-compose.yml` with LiveKit server:
   ```yaml
   services:
     livekit:
       image: livekit/livekit-server:latest
       command: --dev --node-ip=127.0.0.1
       ports:
         - "7880:7880"
   ```

2. Create `src/voice/livekit_agent.py`:
   - Use `livekit.agents.VoiceAssistant`
   - Configure ASR (Deepgram or OpenAI Whisper)
   - Configure TTS (OpenAI TTS or ElevenLabs)
   - Wire to existing agents (visit planner, meeting prep, summarizer)

3. Implement function calling:
   - Map LangChain tools to LiveKit function definitions
   - Handle tool responses in voice context

4. Add conversation management:
   - Track session state
   - Handle multi-turn dialogue
   - Maintain context across turns

**Acceptance Criteria:**
- [x] Voice input transcribed correctly
- [x] Agent responds via voice
- [x] Latency <2s for simple queries
- [x] Multi-turn conversations work
- [x] Graceful error handling (failed ASR, timeouts)

**Files to Create:**
- `docker-compose.yml`
- `src/voice/livekit_agent.py`
- `src/voice/asr_service.py`
- `src/voice/tts_service.py`
- `src/voice/voice_orchestrator.py`

---

#### Feature 8: Voice Demo Script
**Description:** Standalone script to test voice interaction locally

**Implementation Steps:**
1. Create `demos/voice_demo.py`:
   - Initialize LiveKit agent
   - Create or join room
   - Provide simple UI feedback (console output)
   - Log ASR transcriptions and agent responses

2. Add sample voice commands:
   - "Plan my day"
   - "Prepare me for Acme Corp"
   - "Summarize this call: [mock transcript]"

**Acceptance Criteria:**
- [x] Runnable with `python demos/voice_demo.py`
- [x] Connects to local LiveKit server
- [x] Shows real-time transcription
- [x] Demonstrates all 3 agents via voice

**Files to Create:**
- `demos/voice_demo.py`
- `demos/cli_demo.py` (text-based fallback)

---

### 🟢 P2: API & Developer Tools (Should Have - Week 1)

#### Feature 9: FastAPI REST Endpoints
**Description:** Programmatic API for agents

**Implementation Steps:**
1. Create `src/api/main.py`:
   - Initialize FastAPI app
   - Add CORS middleware
   - Health check endpoint

2. Create `src/api/routes.py` with endpoints:
   - `POST /api/v1/plan-visits` → Visit Planner Agent
   - `POST /api/v1/prepare-meeting` → Meeting Prep Agent
   - `POST /api/v1/summarize-call` → Call Summarizer Agent

3. Create `src/api/schemas.py`:
   - Pydantic request/response models
   - Input validation

**Acceptance Criteria:**
- [x] All endpoints return valid responses
- [x] Request validation works (reject invalid inputs)
- [x] Error responses are informative
- [x] API docs auto-generated (Swagger UI)

**Files to Create:**
- `src/api/main.py`
- `src/api/routes.py`
- `src/api/schemas.py`

---

#### Feature 10: CLI Demo
**Description:** Text-based demo for quick testing without voice

**Implementation Steps:**
1. Create `demos/cli_demo.py`:
   - Simple REPL interface
   - Commands: `plan`, `prep [company]`, `summarize [text]`
   - Pretty-print agent responses

2. Add interactive mode:
   ```
   > plan
   [Agent thinking...]
   Visit Recommendations:
   1. TechStart Inc - High churn risk (0.78)...
   
   > prep Acme Corp
   [Agent thinking...]
   Meeting Preparation for Acme Corp:
   ...
   ```

**Acceptance Criteria:**
- [x] Works without LiveKit dependency
- [x] Fast iteration for testing agents
- [x] Clear output formatting

**Files to Create:**
- `demos/cli_demo.py`

---

### 🔵 P3: Memory & Advanced Features (Nice to Have - Week 2)

#### Feature 11: Vector Memory Store
**Description:** Long-term memory for agent context

**Implementation Steps:**
1. Create `src/memory/vector_store.py`:
   - Initialize Chroma (or FAISS)
   - Store embeddings of:
     * Sales notes
     * Meeting summaries
     * Successful customer interactions

2. Add retrieval to agents:
   - Meeting Prep: "Find similar successful customers"
   - Visit Planner: "Retrieve historical visit patterns"

**Acceptance Criteria:**
- [x] Embeddings stored and retrievable
- [x] Semantic search works
- [x] Integrated into at least one agent

**Files to Create:**
- `src/memory/vector_store.py`
- `src/memory/state_manager.py`

---

#### Feature 12: Conversation State Management
**Description:** Track multi-turn dialogue state

**Implementation Steps:**
1. Create `src/memory/state_manager.py`:
   - Session state storage
   - Context windows
   - Follow-up question handling

2. Example:
   ```
   User: "Plan my day"
   Agent: [Returns 5 customers]
   User: "Tell me more about the first one"
   Agent: [Retrieves context from state, provides details about customer 1]
   ```

**Acceptance Criteria:**
- [x] State persists across turns within session
- [x] Agents can reference previous outputs
- [x] State clears on new session

**Files to Create:**
- `src/memory/state_manager.py`

---

### 🟣 P4: Testing & Quality (Must Have - Week 1-2)

#### Feature 13: Unit Test Suite
**Description:** Comprehensive test coverage

**Implementation Steps:**
1. Create test files:
   - `tests/test_tools/test_sql_generation.py` (20+ cases)
   - `tests/test_agents/test_visit_planner.py`
   - `tests/test_agents/test_meeting_prep.py`
   - `tests/test_agents/test_call_summarizer.py`

2. Use pytest fixtures:
   - Mock LLM responses
   - Test database setup
   - Mock API calls

3. Measure coverage:
   ```bash
   pytest --cov=src --cov-report=html
   # Target: >70% coverage
   ```

**Acceptance Criteria:**
- [x] All tests passing
- [x] >70% code coverage
- [x] Tests run in <30 seconds
- [x] CI-ready (can run in GitHub Actions)

**Files to Create:**
- `tests/conftest.py`
- `tests/test_tools/*.py`
- `tests/test_agents/*.py`
- `tests/test_api/*.py`

---

#### Feature 14: SQL Accuracy Benchmark
**Description:** Measure text-to-SQL performance

**Implementation Steps:**
1. Create `tests/test_tools/sql_benchmark.py`:
   - 30+ test queries with ground truth SQL
   - Metrics:
     * Exact match accuracy
     * Table selection accuracy
     * JOIN correctness
     * WHERE clause correctness

2. Generate report:
   ```
   SQL Generation Benchmark Results
   ================================
   CRM Tool:
   - Exact match: 87% (26/30)
   - Table selection: 95% (28/30)
   - JOIN correctness: 90% (18/20)
   
   ERP Tool:
   - Exact match: 85% (25/30)
   ...
   ```

**Acceptance Criteria:**
- [x] >85% exact match accuracy
- [x] >90% table selection accuracy
- [x] Benchmark runs automatically

**Files to Create:**
- `tests/test_tools/sql_benchmark.py`
- `scripts/run_benchmarks.py`

---

### 📚 P5: Documentation (Must Have - Final Day)

#### Feature 15: Comprehensive README
**Description:** Portfolio-quality README with demo

**Structure:**
```markdown
# Voice-First Field Sales Agent

[Demo GIF or video]

## Overview
Brief description of the project and its connection to Acto

## Features
- ✅ Voice-enabled agentic workflows
- ✅ Text-to-SQL for CRM/ERP queries
- ✅ Multi-turn conversations
- ✅ Production-ready patterns

## Quick Start
```bash
# 5-minute setup
git clone ...
pip install -r requirements.txt
python scripts/init_databases.py
python demos/cli_demo.py
```

## Architecture
[Architecture diagram]

## Mapping to Acto Job Description
| Job Requirement | Implementation |
| "Design agentic workflows" | Visit Planner, Meeting Prep, Call Summarizer |
...

## API Documentation
...

## Testing
...

## Future Enhancements
...
```

**Acceptance Criteria:**
- [x] README is comprehensive (1500+ words)
- [x] Includes demo video or GIF
- [x] Architecture diagram included
- [x] Quick start works in <5 minutes
- [x] Explicitly maps to Acto job description

**Files to Create:**
- `README.md`
- `docs/architecture.md`
- `docs/api_reference.md`
- `docs/deployment.md`

---

#### Feature 16: Demo Video
**Description:** 2-3 minute walkthrough video

**Content:**
1. Introduction (15s)
   - Project purpose
   - Connection to Acto

2. Text-to-SQL Demo (30s)
   - Show natural language query
   - Show generated SQL
   - Show results

3. Voice Agent Demo (60s)
   - "Plan my day" voice command
   - Agent response with recommendations
   - "Prepare me for Acme Corp" command
   - Agent provides talking points

4. Code Walkthrough (30s)
   - Quick tour of project structure
   - Highlight key components (agents, tools, voice layer)

5. Closing (15s)
   - Key achievements
   - Future enhancements

**Tools:**
- Loom or OBS Studio for screen recording
- Simple editing (cuts, captions)

**Acceptance Criteria:**
- [x] 2-3 minutes long
- [x] High quality (1080p, clear audio)
- [x] Demonstrates all core features
- [x] Uploaded to YouTube/Vimeo
- [x] Linked in README

---

## Implementation Priority Order

**Week 1 - Days 1-2: Foundation**
1. ✅ Feature 1: Mock Database Layer
2. ✅ Feature 2: CRM Text-to-SQL Tool
3. ✅ Feature 3: ERP Text-to-SQL Tool
4. ✅ Feature 14: SQL Accuracy Benchmark

**Week 1 - Days 3-4: Agents**
5. ✅ Feature 4: Visit Planner Agent
6. ✅ Feature 5: Meeting Prep Agent
7. ✅ Feature 6: Call Summarizer Agent
8. ✅ Feature 10: CLI Demo

**Week 1 - Days 5-6: Voice**
9. ✅ Feature 7: LiveKit Voice Agent
10. ✅ Feature 8: Voice Demo Script
11. ✅ Feature 9: FastAPI REST Endpoints

**Week 1-2 - Day 7: Quality & Docs**
12. ✅ Feature 13: Unit Test Suite
13. ✅ Feature 15: Comprehensive README
14. ✅ Feature 16: Demo Video
15. (Optional) Feature 11: Vector Memory
16. (Optional) Feature 12: State Management

---

## Feature Mapping to Acto Job Description

| Acto Requirement | Our Features |
|------------------|--------------|
| "Design & optimize agentic workflows" | Features 4, 5, 6 (3 complete agents) |
| "Build tool-using agents" | Features 2, 3 (text-to-SQL tools) |
| "Develop voice agents (ASR, TTS, dialogue)" | Features 7, 8 (LiveKit integration) |
| "Integrate memory & state" | Features 11, 12 (vector store + state) |
| "Deploy in production" | Feature 9 (FastAPI), docker-compose |
| "Evaluate & improve" | Feature 14 (SQL benchmark) |
| "Translate product needs" | Entire project (user stories → implementation) |

---

## Code Quality Checklist

Before marking any feature complete:
- [ ] Code follows Python best practices (PEP 8)
- [ ] All functions have type hints
- [ ] All functions have docstrings
- [ ] No hardcoded values (use config/env vars)
- [ ] Error handling implemented
- [ ] Logging added for debugging
- [ ] Tests written and passing
- [ ] No security vulnerabilities (SQL injection, etc.)

---

## Windsurf-Specific Instructions

**When implementing each feature:**

1. **Start with file structure:**
   ```
   Create file: src/agents/visit_planner.py
   ```

2. **Implement incrementally:**
   - Start with simple version
   - Add complexity iteratively
   - Test after each step

3. **Use comments for guidance:**
   ```python
   # Step 1: Initialize agent with tools
   # Step 2: Define system prompt
   # Step 3: Create agent executor
   # Step 4: Execute workflow
   ```

4. **Leverage existing code:**
   - Reuse base classes
   - Follow established patterns
   - Don't reinvent utilities

5. **Test as you go:**
   - Run tests after each feature
   - Fix issues immediately
   - Don't accumulate technical debt

6. **Document inline:**
   - Add docstrings to all functions
   - Comment complex logic
   - Update README as features complete

---

This feature list provides everything Windsurf needs to build the project systematically. Each feature is self-contained, testable, and contributes to the final portfolio-ready demo.
