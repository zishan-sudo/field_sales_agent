# Development Guide

## Getting Started

### Prerequisites
- Python 3.11 or higher
- uv package manager
- Docker and Docker Compose (for LiveKit)
- OpenAI API key

### Setup Instructions

1. **Clone and Setup**
```bash
git clone <repository-url>
cd field-sales-agent
uv sync --dev
```

2. **Environment Configuration**
```bash
cp .env.example .env
# Edit .env with your API keys
```

3. **Initialize Databases**
```bash
uv run python scripts/init_databases.py
uv run python scripts/seed_mock_data.py
```

4. **Start Services**
```bash
# Start LiveKit (for voice features)
docker-compose up -d livekit

# Start API server
uv run uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000
```

## Development Workflow

### Code Quality

#### Linting and Formatting
```bash
# Run linter
uv run ruff check src tests

# Auto-fix issues
uv run ruff check --fix src tests

# Format code
uv run ruff format src tests
```

#### Type Checking
```bash
uv run mypy src
```

### Testing

#### Run All Tests
```bash
uv run pytest tests/ -v --cov=src --cov-report=term-missing
```

#### Run Specific Tests
```bash
# Tool tests
uv run pytest tests/test_tools.py -v

# Agent tests
uv run pytest tests/test_agents.py -v

# SQL benchmarks
uv run pytest tests/test_sql_benchmarks.py -v
```

#### Test Coverage
```bash
# Generate coverage report
uv run pytest --cov=src --cov-report=html
open htmlcov/index.html
```

### Database Management

#### Reset Databases
```bash
uv run python scripts/clear_databases.py
uv run python scripts/seed_mock_data.py
```

#### Database Schema Changes
1. Update schema files in `src/database/`
2. Run `scripts/clear_databases.py`
3. Update seed data if needed
4. Run `scripts/seed_mock_data.py`

### API Development

#### Local API Testing
```bash
# Health check
curl http://localhost:8000/health

# Test endpoints
./demos/api_demo.sh
```

#### API Documentation
- Visit http://localhost:8000/docs
- Interactive OpenAPI/Swagger UI
- Test endpoints directly in browser

### Voice Development

#### CLI Demo
```bash
uv run python demos/cli_demo.py
```

#### Voice Demo
```bash
# Requires valid OpenAI API key
uv run python demos/voice_demo.py
```

#### Voice Testing
1. Start LiveKit: `docker-compose up -d livekit`
2. Run voice demo
3. Open http://localhost:8080 for web interface

## Project Structure

```
field_sales_agent/
├── src/                    # Source code
│   ├── agents/            # AI agents
│   ├── api/               # FastAPI application
│   ├── database/          # Database models and schemas
│   ├── memory/            # Memory and state management
│   ├── tools/             # Data access tools
│   ├── utils/             # Utilities and configuration
│   └── voice/             # Voice integration
├── tests/                  # Test suite
├── demos/                  # Demo applications
├── scripts/               # Utility scripts
├── docs/                   # Documentation
├── data/                   # Database files
└── pyproject.toml         # Project configuration
```

## Adding New Features

### Adding a New Agent

1. **Create Agent Class**
```python
# src/agents/new_agent.py
from .base_agent import BaseAgent

class NewAgent(BaseAgent):
    def get_system_prompt(self) -> str:
        return "You are a new agent..."
    
    async def execute(self, query: str, context=None):
        # Implementation
        pass
```

2. **Add Tests**
```python
# tests/test_agents.py
class TestNewAgent:
    @pytest.mark.asyncio
    async def test_execute(self):
        # Test implementation
        pass
```

3. **Register in Voice Orchestrator**
```python
# src/voice/voice_orchestrator.py
self.agents["new_agent"] = NewAgent(llm, tools)
```

4. **Add API Endpoint**
```python
# src/api/routes.py
@router.post("/new-endpoint")
async def new_endpoint(request: NewRequest):
    # Implementation
    pass
```

### Adding a New Tool

1. **Create Tool Class**
```python
# src/tools/new_tool.py
from .base_tool import BaseTool

class NewTool(BaseTool):
    def __init__(self):
        super().__init__("new_tool", "Description of tool")
    
    async def execute(self, query: str, **kwargs):
        # Implementation
        pass
```

2. **Add Tests**
```python
# tests/test_tools.py
class TestNewTool:
    @pytest.mark.asyncio
    async def test_execute(self):
        # Test implementation
        pass
```

3. **Integrate with Agents**
```python
# src/agents/agent_using_tool.py
from ..tools.new_tool import NewTool

def __init__(self, llm):
    self.tools["new"] = NewTool()
```

## Debugging

### Common Issues

#### Database Connection Errors
```bash
# Check database files
ls -la data/

# Reinitialize databases
uv run python scripts/clear_databases.py
uv run python scripts/init_databases.py
```

#### API Key Issues
```bash
# Check environment variables
uv run python -c "from src.utils.config import get_settings; print(get_settings().openai_api_key[:20] + '...')"

# Test API connection
uv run python -c "from langchain_openai import ChatOpenAI; llm = ChatOpenAI(); print('API key valid')"
```

#### Voice Issues
```bash
# Check LiveKit status
docker-compose ps livekit

# Check LiveKit logs
docker-compose logs livekit

# Restart LiveKit
docker-compose restart livekit
```

### Debug Mode

#### Enable Debug Logging
```bash
# Set in .env
LOG_LEVEL=DEBUG

# Or temporarily
export LOG_LEVEL=DEBUG
uv run python demos/cli_demo.py
```

#### Python Debugging
```python
# Add breakpoints
import pdb; pdb.set_trace()

# Or use ipdb (if installed)
import ipdb; ipdb.set_trace()
```

#### API Debugging
```bash
# Enable debug mode
uv run uvicorn src.api.main:app --reload --log-level debug

# Check request/response
curl -v http://localhost:8000/health
```

## Performance Optimization

### Database Optimization

#### Add Indexes
```python
# src/database/crm_schema.py
class Account(Base):
    company_name = Column(String(255), index=True)  # Add index
    churn_risk_score = Column(Float, index=True)      # Add index
```

#### Query Optimization
```python
# Use LIMIT clauses
sql = "SELECT * FROM accounts LIMIT 10"

# Use specific columns
sql = "SELECT account_id, company_name FROM accounts"
```

### Memory Optimization

#### Session Cleanup
```python
# Automatic session timeout
conversation_manager = ConversationStateManager(session_timeout=1800)  # 30 minutes
```

#### Vector Store Optimization
```python
# Limit vector store size
vector_store = VectorStore(max_documents=10000)
```

## Deployment

### Development Deployment
```bash
# Local development
uv run uvicorn src.api.main:app --reload
docker-compose up -d livekit
```

### Production Deployment
```bash
# Production build
uv sync --no-dev
uv run uvicorn src.api.main:app --host 0.0.0.0 --port 8000 --workers 4

# With Docker
docker build -t field-sales-agent .
docker run -p 8000:8000 field-sales-agent
```

### Environment Variables

#### Required for Production
```bash
OPENAI_API_KEY=sk-...
LIVEKIT_URL=wss://your-livekit-server
LIVEKIT_API_KEY=your-key
LIVEKIT_API_SECRET=your-secret
```

#### Optional for Production
```bash
DEEPGRAM_API_KEY=...          # Alternative ASR
ELEVENLABS_API_KEY=...       # Alternative TTS
ENVIRONMENT=production
LOG_LEVEL=INFO
```

## Contributing

### Code Style

#### Python Style Guide
- Follow PEP 8
- Use type hints
- Maximum line length: 88 characters
- Use f-strings for string formatting

#### Documentation
- Docstrings for all public functions and classes
- Type hints in function signatures
- Comments for complex logic

### Git Workflow

#### Branch Naming
- `feature/description` for new features
- `bugfix/description` for bug fixes
- `hotfix/description` for urgent fixes

#### Commit Messages
```
type(scope): description

feat(agents): add new meeting prep agent
fix(api): handle null values in response
docs(readme): update setup instructions
```

### Pull Request Process

1. Create feature branch
2. Make changes with tests
3. Ensure all tests pass
4. Update documentation
5. Submit pull request
6. Code review and merge

## Troubleshooting

### Common Errors

#### ImportError: No module named 'src'
```bash
# Ensure you're in project root
cd field_sales-agent

# Use uv run
uv run python scripts/script.py
```

#### SQLAlchemy Error
```bash
# Clear and reinitialize databases
uv run python scripts/clear_databases.py
uv run python scripts/init_databases.py
uv run python scripts/seed_mock_data.py
```

#### LiveKit Connection Error
```bash
# Check Docker status
docker-compose ps

# Restart services
docker-compose down
docker-compose up -d
```

### Getting Help

#### Logs
```bash
# Check application logs
tail -f logs/field_sales_agent.log

# Check Docker logs
docker-compose logs -f
```

#### Debug Information
```bash
# System information
uv run python -c "import sys; print(sys.version)"

# Package information
uv run python -c "import langchain; print(langchain.__version__)"

# Environment check
uv run python -c "from src.utils.config import get_settings; print(get_settings())"
```
