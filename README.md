# Voice-First Field Sales Agent

🚀 **AI-powered voice assistant for field sales representatives**

A sophisticated voice-first agentic AI system that helps field sales representatives optimize their daily activities through intelligent conversation, data analysis, and automated workflow orchestration.

## ✨ Key Features

- 🎤 **Voice-First Interface**: Natural voice interaction with LiveKit-powered real-time communication
- 🤖 **Intelligent Agents**: Three specialized AI agents for visit planning, meeting preparation, and call summarization
- 🔍 **Text-to-SQL Tools**: Natural language to SQL conversion for CRM and ERP database queries
- 🧠 **Memory & Context**: Vector-based conversation memory and session state management
- 📊 **Data Integration**: SQLite databases with realistic CRM and ERP mock data
- 🌐 **REST API**: FastAPI-based programmatic access with OpenAPI documentation
- 🧪 **Production Ready**: Comprehensive testing, error handling, and monitoring

## 🏗️ Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Voice Layer   │    │   Agent Layer   │    │   Tool Layer    │
│                 │    │                 │    │                 │
│ • LiveKit Agent │◄──►│ • Visit Planner │◄──►│ • CRM Tool      │
│ • ASR/TTS       │    │ • Meeting Prep  │    │ • ERP Tool      │
│ • Voice Orch.   │    │ • Call Summar.  │    │ • Calendar Tool │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Memory Layer  │    │   Data Layer    │    │   API Layer     │
│                 │    │                 │    │                 │
│ • Vector Store  │    │ • CRM Database  │    │ • FastAPI       │
│ • Conv. State   │    │ • ERP Database  │    │ • REST Endpoints│
│ • Session Mgmt  │    │ • Seed Data     │    │ • OpenAPI Docs  │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## 🚀 Quick Start

### Prerequisites

- Python 3.11 or higher
- uv package manager
- Docker and Docker Compose (for voice features)
- OpenAI API key

### Installation

```bash
# Clone the repository
git clone <repository-url>
cd field-sales-agent

# Install dependencies
uv sync --dev

# Set up environment
cp .env.example .env
# Edit .env with your API keys

# Initialize databases
uv run python scripts/init_databases.py
uv run python scripts/seed_mock_data.py
```

### Environment Configuration

Create a `.env` file with your API keys:

```bash
# Required
OPENAI_API_KEY=sk-your-openai-api-key

# Optional voice services
DEEPGRAM_API_KEY=your-deepgram-key
ELEVENLABS_API_KEY=your-elevenlabs-key

# LiveKit (for voice features)
LIVEKIT_URL=ws://localhost:7880
LIVEKIT_API_KEY=devkey
LIVEKIT_API_SECRET=secret
```

### Running the Application

#### 1. Start the API Server
```bash
uv run uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000
```

#### 2. Start Voice Services (Optional)
```bash
# Start LiveKit for voice features
docker-compose up -d livekit

# Run voice demo
uv run python demos/voice_demo.py
```

#### 3. Try the CLI Demo
```bash
uv run python demos/cli_demo.py
```

## 📚 Documentation

- [**Architecture Guide**](ARCHITECTURE.md) - Detailed system architecture
- [**Development Guide**](docs/DEVELOPMENT_GUIDE.md) - Development setup and workflows
- [**API Reference**](docs/API_REFERENCE.md) - Complete API documentation
- [**Feature List**](Feature-List.md) - Detailed feature specifications

## 🎯 Core Capabilities

### 1. Visit Planning Agent
Optimizes daily customer visit schedules based on:
- Churn risk analysis
- Revenue potential
- Last contact dates
- Active opportunities

```bash
# CLI Example
> plan today
📋 Visit Plan: Visit ACC001 first (high churn risk), then ACC002...
```

### 2. Meeting Preparation Agent
Generates comprehensive meeting prep including:
- Account overview and history
- Recent interactions and opportunities
- Personalized talking points
- Risk factors and objections

```bash
# CLI Example
> prep Acme Corp
📝 Meeting Prep: Account overview: Technology company, $2M annual revenue...
```

### 3. Call Summarization Agent
Converts voice call transcripts into structured CRM notes:
- Account and contact identification
- Key discussion points
- Decisions and commitments
- Follow-up actions with deadlines

```bash
# CLI Example
> summarize Customer said they want to renew but need pricing review
📋 Call Summary: Customer expressed interest in renewal with pricing concerns...
```

### 4. Database Query Tools
Natural language to SQL conversion for:
- CRM data (accounts, contacts, opportunities, notes)
- ERP data (products, orders, inventory)
- Calendar integration

```bash
# CLI Example
> query crm Show high churn risk accounts
🔍 Results: ACC001 - High churn risk (0.84), ACC002 - Medium risk (0.67)...
```

## 🌐 API Usage

### REST API Endpoints

```bash
# Health check
curl http://localhost:8000/health

# Plan visits
curl -X POST http://localhost:8000/api/v1/plan-visits \
  -H "Content-Type: application/json" \
  -d '{"max_visits": 3}'

# Prepare meeting
curl -X POST http://localhost:8000/api/v1/prepare-meeting \
  -H "Content-Type: application/json" \
  -d '{"company_name": "Acme Corp"}'

# Query database
curl -X POST http://localhost:8000/api/v1/query \
  -H "Content-Type: application/json" \
  -d '{"query": "Show high churn risk accounts", "tool": "crm"}'
```

### Interactive API Documentation
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## 🧪 Testing

### Run All Tests
```bash
uv run pytest tests/ -v --cov=src --cov-report=term-missing
```

### SQL Accuracy Benchmarks
```bash
uv run pytest tests/test_sql_benchmarks.py -v
```

### Test Coverage Report
```bash
uv run pytest --cov=src --cov-report=html
open htmlcov/index.html
```

## 🛠️ Development

### Code Quality
```bash
# Lint and format
uv run ruff check --fix src tests
uv run ruff format src tests

# Type checking
uv run mypy src
```

### Database Management
```bash
# Reset databases
uv run python scripts/clear_databases.py
uv run python scripts/seed_mock_data.py
```

### API Testing
```bash
# Run API demo
./demos/api_demo.sh
```

## 📊 Performance Metrics

### SQL Accuracy Benchmarks
- Table Selection Accuracy: >85%
- Query Correctness: >70%
- Response Time: <2 seconds

### System Performance
- API Response Time: <500ms
- Voice Latency: <1 second
- Concurrent Users: 100+

## 🔧 Configuration

### Model Settings
```python
# In .env
DEFAULT_LLM_MODEL=gpt-4o-mini
TEXT_TO_SQL_MODEL=gpt-4o
TEMPERATURE=0.0
MAX_TOKENS=1000
```

### Database Settings
```python
# In .env
CRM_DATABASE_URL=sqlite:///./data/crm.db
ERP_DATABASE_URL=sqlite:///./data/erp.db
```

### Voice Settings
```python
# In .env
VOICE_MODEL=alloy
SAMPLE_RATE=24000
```

## 🚀 Deployment

### Development
```bash
uv run uvicorn src.api.main:app --reload
docker-compose up -d livekit
```

### Production
```bash
# Build and deploy
uv sync --no-dev
uv run uvicorn src.api.main:app --host 0.0.0.0 --port 8000 --workers 4

# With Docker
docker build -t field-sales-agent .
docker run -p 8000:8000 field-sales-agent
```

### Docker Compose
```bash
# Full stack deployment
docker-compose up -d
```

## 🔒 Security

### Data Privacy
- Local SQLite databases (no cloud storage)
- Optional vector store (can be disabled)
- Session timeout and cleanup

### API Security
- Input validation with Pydantic
- SQL injection prevention
- Error handling without information leakage

### Voice Security
- Secure WebSocket connections
- API key management
- No voice data persistence by default

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/amazing-feature`
3. Make changes and add tests
4. Ensure all tests pass: `uv run pytest`
5. Submit a pull request

### Development Workflow
- Follow PEP 8 style guidelines
- Add type hints to all functions
- Include docstrings for public APIs
- Write tests for new features

## 📈 Roadmap

### Phase 1: Core Features ✅
- [x] Basic agent implementation
- [x] Text-to-SQL tools
- [x] Voice integration
- [x] API layer

### Phase 2: Enhanced Features ✅
- [x] Memory and state management
- [x] Comprehensive testing
- [x] Documentation
- [x] Demo applications

### Phase 3: Advanced Features (Future)
- [ ] Real CRM/ERP integration
- [ ] Multi-language support
- [ ] Advanced analytics
- [ ] Mobile applications

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Built with [LangChain](https://langchain.com/) for LLM orchestration
- Powered by [OpenAI](https://openai.com/) for AI capabilities
- Voice communication via [LiveKit](https://livekit.io/)
- Database management with [SQLAlchemy](https://sqlalchemy.org/)

## 📞 Support

For questions and support:

1. Check the [documentation](docs/)
2. Review [GitHub Issues](https://github.com/your-repo/issues)
3. Join our [Discord community](https://discord.gg/your-server)

---

**Built with ❤️ for field sales professionals**
