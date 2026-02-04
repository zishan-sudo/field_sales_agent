#!/bin/bash

# API Demo Script for Field Sales Agent
# Usage: ./api_demo.sh

BASE_URL="http://localhost:8000/api/v1"

echo "🚀 Field Sales Agent API Demo"
echo "=========================="

# Check if API is running
echo "📡 Checking API status..."
curl -s "$BASE_URL/../health" | python3 -m json.tool
echo ""

# Test 1: Database Query - CRM
echo "🔍 Test 1: Query CRM Database"
echo "Query: Show me customers with high churn risk"
curl -s -X POST "$BASE_URL/query" \
  -H "Content-Type: application/json" \
  -d '{"query": "Show me customers with high churn risk", "tool": "crm"}' | \
  python3 -c "import sys, json; data=json.load(sys.stdin); print('Result:', data['result'][:200] + '...' if len(data['result']) > 200 else data['result'])"
echo ""

# Test 2: Database Query - ERP
echo "🔍 Test 2: Query ERP Database"
echo "Query: What are our highest margin products?"
curl -s -X POST "$BASE_URL/query" \
  -H "Content-Type: application/json" \
  -d '{"query": "What are our highest margin products?", "tool": "erp"}' | \
  python3 -c "import sys, json; data=json.load(sys.stdin); print('Result:', data['result'][:200] + '...' if len(data['result']) > 200 else data['result'])"
echo ""

# Test 3: Visit Planning
echo "📅 Test 3: Plan Visits"
curl -s -X POST "$BASE_URL/plan-visits" \
  -H "Content-Type: application/json" \
  -d '{"date": "2024-01-31", "max_visits": 3}' | \
  python3 -c "import sys, json; data=json.load(sys.stdin); print('Plan:', data['visit_plan'][:200] + '...' if len(data['visit_plan']) > 200 else data['visit_plan'])"
echo ""

# Test 4: Meeting Preparation
echo "📝 Test 4: Meeting Preparation"
curl -s -X POST "$BASE_URL/prepare-meeting" \
  -H "Content-Type: application/json" \
  -d '{"company_name": "Acme Corp"}' | \
  python3 -c "import sys, json; data=json.load(sys.stdin); print('Prep:', data['meeting_prep'][:200] + '...' if len(data['meeting_prep']) > 200 else data['meeting_prep'])"
echo ""

# Test 5: Call Summarization
echo "📞 Test 5: Call Summarization"
curl -s -X POST "$BASE_URL/summarize-call" \
  -H "Content-Type: application/json" \
  -d '{"transcript": "Customer John from TechCorp said they are happy with our software but concerned about pricing. They want to renew but need a 10% discount. I promised to get back to them by Friday."}' | \
  python3 -c "import sys, json; data=json.load(sys.stdin); print('Summary:', data['formatted_summary'][:200] + '...' if len(data['formatted_summary']) > 200 else data['formatted_summary'])"
echo ""

# Test 6: Database Statistics
echo "📊 Test 6: Database Statistics"
curl -s "$BASE_URL/database/stats" | python3 -m json.tool
echo ""

# Test 7: Agent Status
echo "🤖 Test 7: Agent Status"
curl -s "$BASE_URL/agents/status" | python3 -m json.tool
echo ""

echo "✅ API Demo Complete!"
echo "📚 API Documentation: http://localhost:8000/docs"
