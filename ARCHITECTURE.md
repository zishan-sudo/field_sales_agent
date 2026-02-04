# Architecture Documentation

## Overview

The Voice-First Field Sales Agent is a sophisticated AI-powered assistant designed to help field sales representatives optimize their daily activities through voice interaction and intelligent data analysis.

## System Architecture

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

## Core Components

### 1. Voice Layer
- **LiveKit Agent**: Real-time voice communication
- **ASR Service**: Speech-to-text conversion (OpenAI Whisper)
- **TTS Service**: Text-to-speech synthesis (OpenAI TTS)
- **Voice Orchestrator**: Manages voice workflow and intent detection

### 2. Agent Layer
- **Visit Planner Agent**: Creates optimized daily visit schedules
- **Meeting Prep Agent**: Generates talking points for customer meetings
- **Call Summarizer Agent**: Converts call transcripts to structured notes

### 3. Tool Layer
- **CRM Tool**: Text-to-SQL for customer relationship data
- **ERP Tool**: Text-to-SQL for order and product data
- **Calendar Tool**: Mock calendar integration for scheduling

### 4. Memory Layer (Optional)
- **Vector Store**: ChromaDB for conversation memory
- **Conversation State**: Session management and context tracking
- **Session Manager**: Handles conversation history and user profiles

### 5. Data Layer
- **CRM Database**: SQLite with accounts, contacts, opportunities, notes
- **ERP Database**: SQLite with products, orders, order items
- **Seed Data Generator**: Realistic mock data for testing

### 6. API Layer
- **FastAPI**: RESTful API endpoints
- **Pydantic Schemas**: Request/response validation
- **OpenAPI Documentation**: Interactive API docs

## Data Flow

### Voice Interaction Flow
1. User speaks → ASR converts to text
2. Voice Orchestrator detects intent
3. Route to appropriate agent
4. Agent uses tools to query databases
5. Generate response → TTS converts to speech
6. Response delivered to user

### API Interaction Flow
1. HTTP request → FastAPI endpoint
2. Request validation with Pydantic
3. Agent execution with tools
4. Response formatting
5. JSON response with results

## Technology Stack

### Core Technologies
- **Python 3.13**: Main programming language
- **FastAPI**: Web framework for API layer
- **LiveKit**: Real-time voice communication
- **LangChain**: LLM orchestration and tool integration
- **OpenAI**: LLM, ASR, and TTS services
- **SQLAlchemy**: Database ORM
- **ChromaDB**: Vector database (optional)

### Database
- **SQLite**: Lightweight database for CRM/ERP data
- **Mock Data**: Realistic test data generation

### Development Tools
- **uv**: Package management and virtual environments
- **pytest**: Unit testing framework
- **ruff**: Code linting and formatting
- **pytest-cov**: Code coverage reporting

## Security Considerations

### API Security
- Input validation with Pydantic schemas
- SQL injection prevention (read-only queries only)
- Error handling without information leakage

### Data Privacy
- Local SQLite databases (no cloud data storage)
- Optional vector store (can be disabled)
- Session timeout and cleanup

### Voice Security
- Secure WebSocket connections with LiveKit
- API key management through environment variables
- No voice data persistence by default

## Performance Optimizations

### Database Optimization
- Indexed columns for common queries
- Efficient SQL generation with LIMIT clauses
- Connection pooling for concurrent requests

### Caching
- In-memory session state management
- Vector store for conversation context
- Lazy loading of agents and tools

### Scalability
- Stateless API design
- Async/await for concurrent operations
- Horizontal scaling ready architecture

## Deployment Architecture

### Development Environment
```bash
# Local development
uv sync --dev
uv run uvicorn src.api.main:app --reload
docker-compose up -d livekit
```

### Production Deployment
```bash
# Production deployment
uv sync
uv run uvicorn src.api.main:app --host 0.0.0.0 --port 8000
docker-compose up -d
```

### Container Architecture
- **App Container**: Python application with FastAPI
- **LiveKit Container**: Real-time voice server
- **Redis Container**: Session state and caching
- **Nginx Container**: Load balancing and SSL termination

## Monitoring and Observability

### Logging
- Structured logging with contextual information
- Different log levels for development/production
- Error tracking and debugging information

### Metrics
- API response times and error rates
- Database query performance
- Voice interaction latency
- Memory and resource usage

### Health Checks
- Database connectivity checks
- Agent availability monitoring
- API endpoint health status

## Extension Points

### Adding New Agents
1. Inherit from `BaseAgent` class
2. Implement `execute()` and `get_system_prompt()` methods
3. Register in voice orchestrator
4. Add API endpoints if needed

### Adding New Tools
1. Inherit from `BaseTool` class
2. Implement `execute()` method with validation
3. Add to agent tool collections
4. Write unit tests

### Adding New Voice Services
1. Implement `ASRService` or `TTSService` interfaces
2. Add to service factory
3. Update voice agent configuration
4. Test with voice demo

## Testing Strategy

### Unit Tests
- Agent logic testing with mocked dependencies
- Tool functionality testing
- API endpoint testing
- Database schema validation

### Integration Tests
- End-to-end voice workflows
- API integration with real databases
- Multi-agent coordination
- Performance benchmarks

### SQL Accuracy Benchmarks
- Text-to-SQL accuracy measurement
- Table selection accuracy (>85%)
- Query correctness validation
- Performance regression testing

## Future Enhancements

### Advanced Features
- Real CRM/ERP system integration
- Advanced voice biometrics
- Multi-language support
- Mobile application development

### AI Improvements
- Fine-tuned models for domain-specific tasks
- RAG implementation with vector databases
- Advanced conversation memory
- Predictive analytics capabilities

### Enterprise Features
- Multi-tenant architecture
- Advanced security and compliance
- SSO integration
- Advanced analytics dashboard
