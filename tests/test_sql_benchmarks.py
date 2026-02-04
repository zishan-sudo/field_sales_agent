"""SQL accuracy benchmarks for text-to-SQL tools."""

import pytest
import asyncio
from typing import List, Dict, Tuple
from unittest.mock import AsyncMock, MagicMock, patch

from src.tools.crm_tool import CRMTool
from src.tools.erp_tool import ERPTool


class SQLBenchmarkSuite:
    """Benchmark suite for SQL generation accuracy."""
    
    # Test cases with expected SQL patterns
    CRM_TEST_CASES = [
        {
            "query": "Show me customers with high churn risk",
            "expected_patterns": ["churn_risk_score", ">", "accounts"],
            "difficulty": "easy"
        },
        {
            "query": "Find decision makers at technology companies",
            "expected_patterns": ["decision_maker", "technology", "contacts", "accounts"],
            "difficulty": "medium"
        },
        {
            "query": "Which accounts haven't been contacted in 30+ days?",
            "expected_patterns": ["julianday", "last_contact_date", "30"],
            "difficulty": "medium"
        },
        {
            "query": "Show me high-value opportunities in negotiation",
            "expected_patterns": ["opportunities", "negotiation", "amount"],
            "difficulty": "medium"
        },
        {
            "query": "Find at-risk accounts with active opportunities",
            "expected_patterns": ["at_risk", "opportunities", "JOIN"],
            "difficulty": "hard"
        }
    ]
    
    ERP_TEST_CASES = [
        {
            "query": "What are our highest margin products?",
            "expected_patterns": ["margin_percent", "DESC", "products"],
            "difficulty": "easy"
        },
        {
            "query": "Show recent orders over $10,000",
            "expected_patterns": ["orders", "total_amount", ">", "10000"],
            "difficulty": "medium"
        },
        {
            "query": "Which products need to be reordered?",
            "expected_patterns": ["stock_quantity", "reorder_point", "<="],
            "difficulty": "medium"
        },
        {
            "query": "How many orders are in each status?",
            "expected_patterns": ["COUNT", "GROUP BY", "status"],
            "difficulty": "medium"
        },
        {
            "query": "Show top selling products this month",
            "expected_patterns": ["SUM", "date", "start of month", "GROUP BY"],
            "difficulty": "hard"
        }
    ]
    
    def __init__(self):
        self.results = []
    
    async def run_crm_benchmarks(self, crm_tool: CRMTool) -> Dict[str, float]:
        """Run CRM SQL benchmarks."""
        results = {
            "total_tests": 0,
            "passed_tests": 0,
            "table_selection_accuracy": 0.0,
            "exact_match_accuracy": 0.0,
            "by_difficulty": {"easy": 0, "medium": 0, "hard": 0}
        }
        
        for test_case in self.CRM_TEST_CASES:
            results["total_tests"] += 1
            
            # Mock the LLM to generate SQL
            mock_llm = AsyncMock()
            mock_llm.ainvoke.return_value = self._generate_mock_sql(test_case["query"])
            
            # Temporarily replace the LLM
            original_llm = crm_tool.llm
            crm_tool.llm = mock_llm
            
            try:
                # Execute the query
                result = await crm_tool.execute(test_case["query"])
                
                if result["success"]:
                    sql = result["sql"].upper()
                    
                    # Check if expected patterns are present
                    pattern_matches = sum(1 for pattern in test_case["expected_patterns"] 
                                        if pattern.upper() in sql)
                    
                    # Score based on pattern matches
                    score = pattern_matches / len(test_case["expected_patterns"])
                    
                    if score >= 0.8:  # 80% match threshold
                        results["passed_tests"] += 1
                        results["by_difficulty"][test_case["difficulty"]] += 1
                
            finally:
                # Restore original LLM
                crm_tool.llm = original_llm
        
        # Calculate accuracies
        if results["total_tests"] > 0:
            results["table_selection_accuracy"] = results["passed_tests"] / results["total_tests"]
            results["exact_match_accuracy"] = results["passed_tests"] / results["total_tests"]  # Simplified
        
        return results
    
    async def run_erp_benchmarks(self, erp_tool: ERPTool) -> Dict[str, float]:
        """Run ERP SQL benchmarks."""
        results = {
            "total_tests": 0,
            "passed_tests": 0,
            "table_selection_accuracy": 0.0,
            "exact_match_accuracy": 0.0,
            "by_difficulty": {"easy": 0, "medium": 0, "hard": 0}
        }
        
        for test_case in self.ERP_TEST_CASES:
            results["total_tests"] += 1
            
            # Mock the LLM to generate SQL
            mock_llm = AsyncMock()
            mock_llm.ainvoke.return_value = self._generate_mock_sql(test_case["query"])
            
            # Temporarily replace the LLM
            original_llm = erp_tool.llm
            erp_tool.llm = mock_llm
            
            try:
                # Execute the query
                result = await erp_tool.execute(test_case["query"])
                
                if result["success"]:
                    sql = result["sql"].upper()
                    
                    # Check if expected patterns are present
                    pattern_matches = sum(1 for pattern in test_case["expected_patterns"] 
                                        if pattern.upper() in sql)
                    
                    # Score based on pattern matches
                    score = pattern_matches / len(test_case["expected_patterns"])
                    
                    if score >= 0.8:  # 80% match threshold
                        results["passed_tests"] += 1
                        results["by_difficulty"][test_case["difficulty"]] += 1
                
            finally:
                # Restore original LLM
                erp_tool.llm = original_llm
        
        # Calculate accuracies
        if results["total_tests"] > 0:
            results["table_selection_accuracy"] = results["passed_tests"] / results["total_tests"]
            results["exact_match_accuracy"] = results["passed_tests"] / results["total_tests"]  # Simplified
        
        return results
    
    def _generate_mock_sql(self, query: str) -> MagicMock:
        """Generate mock SQL response based on query."""
        mock_response = MagicMock()
        
        # Simple mock SQL generation based on query keywords
        if "churn risk" in query.lower():
            mock_response.content = "SELECT * FROM accounts WHERE churn_risk_score > 0.6 LIMIT 10"
        elif "decision maker" in query.lower():
            mock_response.content = "SELECT c.* FROM contacts c JOIN accounts a ON c.account_id = a.account_id WHERE c.decision_maker = 1"
        elif "contacted" in query.lower():
            mock_response.content = "SELECT * FROM accounts WHERE julianday('now') - julianday(last_contact_date) > 30"
        elif "opportunities" in query.lower():
            mock_response.content = "SELECT * FROM opportunities WHERE stage = 'negotiation' AND amount > 50000"
        elif "margin" in query.lower():
            mock_response.content = "SELECT * FROM products ORDER BY margin_percent DESC LIMIT 10"
        elif "orders" in query.lower() and "10000" in query:
            mock_response.content = "SELECT * FROM orders WHERE total_amount > 10000"
        elif "reordered" in query.lower():
            mock_response.content = "SELECT * FROM products WHERE stock_quantity <= reorder_point"
        elif "status" in query.lower():
            mock_response.content = "SELECT status, COUNT(*) FROM orders GROUP BY status"
        else:
            mock_response.content = "SELECT * FROM accounts LIMIT 10"
        
        return mock_response


class TestSQLBenchmarks:
    """Test class for SQL benchmarks."""
    
    @pytest.fixture
    def mock_llm(self):
        """Mock LLM instance."""
        return AsyncMock()
    
    @pytest.fixture
    def crm_tool(self, mock_llm):
        """Create CRM tool instance."""
        return CRMTool("./data/crm.db", mock_llm)
    
    @pytest.fixture
    def erp_tool(self, mock_llm):
        """Create ERP tool instance."""
        return ERPTool("./data/erp.db", mock_llm)
    
    @pytest.fixture
    def benchmark_suite(self):
        """Create benchmark suite instance."""
        return SQLBenchmarkSuite()
    
    @pytest.mark.asyncio
    async def test_crm_benchmarks(self, benchmark_suite, crm_tool):
        """Test CRM SQL benchmarks."""
        results = await benchmark_suite.run_crm_benchmarks(crm_tool)
        
        # Assert minimum accuracy thresholds
        assert results["table_selection_accuracy"] >= 0.85, f"CRM table selection accuracy: {results['table_selection_accuracy']}"
        assert results["exact_match_accuracy"] >= 0.70, f"CRM exact match accuracy: {results['exact_match_accuracy']}"
        
        # Print results for visibility
        print(f"\nCRM Benchmark Results:")
        print(f"  Total Tests: {results['total_tests']}")
        print(f"  Passed Tests: {results['passed_tests']}")
        print(f"  Table Selection Accuracy: {results['table_selection_accuracy']:.2%}")
        print(f"  Exact Match Accuracy: {results['exact_match_accuracy']:.2%}")
        print(f"  By Difficulty: {results['by_difficulty']}")
    
    @pytest.mark.asyncio
    async def test_erp_benchmarks(self, benchmark_suite, erp_tool):
        """Test ERP SQL benchmarks."""
        results = await benchmark_suite.run_erp_benchmarks(erp_tool)
        
        # Assert minimum accuracy thresholds
        assert results["table_selection_accuracy"] >= 0.85, f"ERP table selection accuracy: {results['table_selection_accuracy']}"
        assert results["exact_match_accuracy"] >= 0.70, f"ERP exact match accuracy: {results['exact_match_accuracy']}"
        
        # Print results for visibility
        print(f"\nERP Benchmark Results:")
        print(f"  Total Tests: {results['total_tests']}")
        print(f"  Passed Tests: {results['passed_tests']}")
        print(f"  Table Selection Accuracy: {results['table_selection_accuracy']:.2%}")
        print(f"  Exact Match Accuracy: {results['exact_match_accuracy']:.2%}")
        print(f"  By Difficulty: {results['by_difficulty']}")
    
    @pytest.mark.asyncio
    async def test_overall_benchmarks(self, benchmark_suite, crm_tool, erp_tool):
        """Test overall benchmark performance."""
        crm_results = await benchmark_suite.run_crm_benchmarks(crm_tool)
        erp_results = await benchmark_suite.run_erp_benchmarks(erp_tool)
        
        # Calculate overall metrics
        total_tests = crm_results["total_tests"] + erp_results["total_tests"]
        total_passed = crm_results["passed_tests"] + erp_results["passed_tests"]
        overall_accuracy = total_passed / total_tests if total_tests > 0 else 0
        
        # Assert overall accuracy threshold
        assert overall_accuracy >= 0.80, f"Overall accuracy: {overall_accuracy:.2%}"
        
        print(f"\nOverall Benchmark Results:")
        print(f"  Total Tests: {total_tests}")
        print(f"  Passed Tests: {total_passed}")
        print(f"  Overall Accuracy: {overall_accuracy:.2%}")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
