# API Reference

## Overview

The Field Sales Agent API provides RESTful endpoints for interacting with the AI agents and tools. The API is built with FastAPI and provides automatic OpenAPI documentation.

## Base URL

```
Development: http://localhost:8000/api/v1
Production: https://your-domain.com/api/v1
```

## Authentication

Currently, the API does not require authentication. In production, implement appropriate authentication mechanisms (API keys, OAuth, etc.).

## Common Response Format

### Success Response
```json
{
  "success": true,
  "data": { ... },
  "metadata": { ... }
}
```

### Error Response
```json
{
  "success": false,
  "error": "Error description",
  "details": { ... }
}
```

## Endpoints

### Health Check

#### GET /health
Check the health status of the API and its components.

**Response:**
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "components": {
    "database": "connected",
    "agents": "ready",
    "tools": "available"
  }
}
```

### Visit Planning

#### POST /plan-visits
Generate a daily visit plan for field sales representatives.

**Request Body:**
```json
{
  "date": "2024-01-31",        // Optional: YYYY-MM-DD format
  "region": "North America",     // Optional: Filter by region
  "rep_id": "REP001",           // Optional: Sales rep ID
  "max_visits": 5               // Optional: Maximum visits (default: 5)
}
```

**Response:**
```json
{
  "success": true,
  "visit_plan": "Visit ACC001 first (high churn risk), then ACC002...",
  "recommendations": [
    "Visit ACC001 - High churn risk account, last contact 30+ days ago",
    "Visit ACC002 - Large opportunity in negotiation stage"
  ],
  "metadata": {
    "agent": "visit_planner",
    "tools_used": ["crm_tool", "erp_tool"]
  }
}
```

### Meeting Preparation

#### POST /prepare-meeting
Generate talking points and preparation for customer meetings.

**Request Body:**
```json
{
  "company_name": "Acme Corp",    // Required: Company to prepare for
  "rep_id": "REP001",             // Optional: Sales rep ID
  "include_history": true         // Optional: Include account history
}
```

**Response:**
```json
{
  "success": true,
  "company_name": "Acme Corp",
  "meeting_prep": "Account overview: Technology company, $2M annual revenue...",
  "talking_points": [
    "Discuss their recent software renewal",
    "Address pricing concerns",
    "Present new AI features"
  ],
  "metadata": {
    "agent": "meeting_prep",
    "tools_used": ["crm_tool", "erp_tool"]
  }
}
```

### Call Summarization

#### POST /summarize-call
Convert call transcripts into structured CRM notes.

**Request Body:**
```json
{
  "transcript": "Customer John from TechCorp said they are happy...", // Required
  "account_id": "ACC001",          // Optional: Account ID if known
  "account_name": "TechCorp"        // Optional: Account name if known
}
```

**Response:**
```json
{
  "success": true,
  "summary": {
    "account_name": "TechCorp",
    "summary": "Customer expressed satisfaction but pricing concerns",
    "key_points": ["Happy with software", "Concerned about pricing"],
    "decisions_made": ["Customer wants to renew"],
    "objections": ["Pricing too high"],
    "next_steps": ["Send pricing options by Friday"],
    "sentiment": "neutral",
    "suggested_followup_date": "Next week"
  },
  "formatted_summary": "Call summary for TechCorp. Overall sentiment: neutral...",
  "metadata": {
    "agent": "call_summarizer",
    "transcript_length": 298
  }
}
```

### Database Queries

#### POST /query
Directly query CRM or ERP databases using natural language.

**Request Body:**
```json
{
  "query": "Show me customers with high churn risk", // Required
  "tool": "crm"                                      // Required: "crm" or "erp"
}
```

**Response:**
```json
{
  "success": true,
  "query": "Show me customers with high churn risk",
  "result": "Account: ACC001 - Singh, Robbins and Matthews, Churn Risk: 0.84...",
  "sql": "SELECT account_id, company_name, churn_risk_score FROM accounts WHERE churn_risk_score > 0.6 LIMIT 10",
  "metadata": {
    "tool": "crm_tool",
    "database": "crm.db"
  }
}
```

### Agent Status

#### GET /agents/status
Get the status of all agents and tools.

**Response:**
```json
{
  "status": "ready",
  "agents": {
    "visit_planner": "ready",
    "meeting_prep": "ready",
    "call_summarizer": "ready"
  },
  "tools": {
    "crm": "ready",
    "erp": "ready"
  }
}
```

### Database Statistics

#### GET /database/stats
Get statistics about the databases.

**Response:**
```json
{
  "crm": {
    "total_accounts": "50",
    "status": "connected"
  },
  "erp": {
    "total_products": "20",
    "status": "connected"
  }
}
```

## Error Handling

### HTTP Status Codes

- `200 OK`: Request successful
- `400 Bad Request`: Invalid request parameters
- `500 Internal Server Error`: Server error

### Error Response Format

```json
{
  "success": false,
  "error": "Invalid query",
  "details": {
    "field": "query",
    "message": "Query cannot be empty"
  }
}
```

### Common Errors

#### Validation Errors
```json
{
  "success": false,
  "error": "Validation error",
  "details": {
    "company_name": "This field is required"
  }
}
```

#### Tool Errors
```json
{
  "success": false,
  "error": "Tool execution failed",
  "details": {
    "tool": "crm_tool",
    "error": "Database connection error"
  }
}
```

#### Agent Errors
```json
{
  "success": false,
  "error": "Agent execution failed",
  "details": {
    "agent": "visit_planner",
    "error": "Could not generate visit plan"
  }
}
```

## Rate Limiting

Currently, no rate limiting is implemented. In production, consider implementing:
- Request rate limits per IP
- Per-user rate limits
- Burst limits for API calls

## Pagination

Most endpoints return limited results. For larger datasets, implement pagination:

```json
{
  "success": true,
  "data": [...],
  "pagination": {
    "page": 1,
    "limit": 10,
    "total": 100,
    "has_next": true
  }
}
```

## SDK Examples

### Python

```python
import requests

# Base URL
BASE_URL = "http://localhost:8000/api/v1"

# Plan visits
response = requests.post(f"{BASE_URL}/plan-visits", json={
    "date": "2024-01-31",
    "max_visits": 3
})
result = response.json()

# Prepare meeting
response = requests.post(f"{BASE_URL}/prepare-meeting", json={
    "company_name": "Acme Corp"
})
prep = response.json()
```

### JavaScript

```javascript
// Base URL
const BASE_URL = "http://localhost:8000/api/v1";

// Plan visits
const response = await fetch(`${BASE_URL}/plan-visits`, {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json'
  },
  body: JSON.stringify({
    date: '2024-01-31',
    max_visits: 3
  })
});
const result = await response.json();

// Prepare meeting
const prepResponse = await fetch(`${BASE_URL}/prepare-meeting`, {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json'
  },
  body: JSON.stringify({
    company_name: 'Acme Corp'
  })
});
const prep = await prepResponse.json();
```

### cURL

```bash
# Plan visits
curl -X POST http://localhost:8000/api/v1/plan-visits \
  -H "Content-Type: application/json" \
  -d '{"date": "2024-01-31", "max_visits": 3}'

# Prepare meeting
curl -X POST http://localhost:8000/api/v1/prepare-meeting \
  -H "Content-Type: application/json" \
  -d '{"company_name": "Acme Corp"}'

# Query CRM
curl -X POST http://localhost:8000/api/v1/query \
  -H "Content-Type: application/json" \
  -d '{"query": "Show high churn risk accounts", "tool": "crm"}'
```

## WebSocket Support

For real-time voice interactions, use WebSocket connections:

```javascript
const ws = new WebSocket('ws://localhost:7880');

ws.onopen = () => {
  console.log('Connected to voice agent');
};

ws.onmessage = (event) => {
  const message = JSON.parse(event.data);
  console.log('Received:', message);
};
```

## OpenAPI Documentation

Interactive API documentation is available at:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Testing the API

### Health Check
```bash
curl http://localhost:8000/health
```

### Full API Demo
```bash
# Run the API demo script
./demos/api_demo.sh
```

### Manual Testing
```bash
# Test all endpoints
curl -X GET http://localhost:8000/api/v1/agents/status
curl -X GET http://localhost:8000/api/v1/database/stats
```

## Integration Examples

### CRM Integration

```python
# Get high-risk accounts
response = requests.post(f"{BASE_URL}/query", json={
    "query": "Show accounts with churn risk > 0.7",
    "tool": "crm"
})

# Use results for follow-up
if response.json()["success"]:
    high_risk_accounts = response.json()["result"]
    # Schedule follow-up calls
```

### ERP Integration

```python
# Check inventory levels
response = requests.post(f"{BASE_URL}/query", json={
    "query": "Products that need reordering",
    "tool": "erp"
})

# Generate purchase orders
if response.json()["success"]:
    low_stock = response.json()["result"]
    # Create purchase orders
```

### Voice Integration

```python
# Voice agent integration
from src.voice.voice_orchestrator import orchestrator

# Process voice request
result = await orchestrator.process_request(
    "Plan my visits for today",
    session_id="user_123"
)
```

## Best Practices

### Error Handling
```python
try:
    response = requests.post(url, json=data)
    response.raise_for_status()
    result = response.json()
    
    if not result.get("success"):
        raise Exception(result.get("error"))
        
except requests.RequestException as e:
    print(f"API request failed: {e}")
except Exception as e:
    print(f"API error: {e}")
```

### Retry Logic
```python
import time
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

# Configure retry strategy
retry_strategy = Retry(
    total=3,
    backoff_factor=1,
    status_forcelist=[429, 500, 502, 503, 504]
)

adapter = HTTPAdapter(max_retries=retry_strategy)
session = requests.Session()
session.mount("http://", adapter)
session.mount("https://", adapter)
```

### Async Requests
```python
import aiohttp
import asyncio

async def make_request(url, data):
    async with aiohttp.ClientSession() as session:
        async with session.post(url, json=data) as response:
            return await response.json()

# Usage
result = await make_request(f"{BASE_URL}/plan-visits", {
    "max_visits": 5
})
```
