"""ERP text-to-SQL tool for querying order and product data."""

from typing import Any, Dict

from langchain_community.utilities import SQLDatabase
from langchain_core.prompts import PromptTemplate
from langchain_core.language_models import BaseLanguageModel
from langchain_community.tools.sql_database.tool import QuerySQLDataBaseTool

from .base_tool import BaseTool
from ..utils.logger import get_logger

logger = get_logger(__name__)


class ERPTool(BaseTool):
    """Text-to-SQL tool for querying ERP database."""
    
    def __init__(self, db_path: str, llm: BaseLanguageModel):
        super().__init__(
            name="query_erp_database",
            description="Useful for querying the ERP database to get information about products, orders, and inventory. Input should be a natural language question about product or order data."
        )
        
        self.db = SQLDatabase.from_uri(f"sqlite:///{db_path}")
        self.llm = llm
        self.execute_query = QuerySQLDataBaseTool(db=self.db)
        
        # Simple SQL generation prompt
        self.sql_prompt = PromptTemplate.from_template(
            """You are a SQL expert. Convert the following natural language question to a SQLite SQL query.

Database Schema:
- products: product_id, product_name, category, unit_price, cost, margin_percent, stock_quantity, reorder_point
- orders: order_id, account_id, order_date, ship_date, total_amount, status, payment_status
- order_items: item_id, order_id, product_id, quantity, unit_price, discount_percent, line_total

Rules:
1. Only use SELECT statements
2. Use proper JOIN syntax (p for products, o for orders, oi for order_items)
3. Include LIMIT 10 unless otherwise specified
4. For date calculations, use date('now', 'start of month') or date('now', 'start of year')
5. Use SUM(), AVG(), COUNT() for aggregations with GROUP BY

Question: {question}

SQL Query:"""
        )
    
    async def execute(self, query: str, **kwargs) -> Dict[str, Any]:
        """Execute a natural language query against the ERP database."""
        try:
            if not self.validate_query(query):
                return {
                    "success": False,
                    "error": "Invalid query",
                    "result": None
                }
            
            logger.info(f"Executing ERP query: {query}")
            
            # Generate SQL using LLM
            prompt = self.sql_prompt.format(question=query)
            sql_response = await self.llm.ainvoke(prompt)
            sql_query = sql_response.content.strip()
            
            # Clean up the SQL query
            if sql_query.startswith("```sql"):
                sql_query = sql_query[6:]
            if sql_query.endswith("```"):
                sql_query = sql_query[:-3]
            sql_query = sql_query.strip()
            
            logger.info(f"Generated SQL: {sql_query}")
            
            # Validate SQL is read-only
            sql_upper = sql_query.upper()
            if any(keyword in sql_upper for keyword in ['INSERT', 'UPDATE', 'DELETE', 'DROP', 'ALTER']):
                return {
                    "success": False,
                    "error": "Only SELECT queries are allowed",
                    "result": None
                }
            
            # Execute query
            result = self.execute_query.invoke(sql_query)
            
            # Format result
            formatted_result = self._format_query_result(result, sql_query)
            
            return {
                "success": True,
                "query": query,
                "sql": sql_query,
                "result": result,
                "formatted_result": formatted_result,
                "metadata": {
                    "tool": "erp_tool",
                    "database": "erp.db"
                }
            }
            
        except Exception as e:
            logger.error(f"Error executing ERP query: {e}")
            return {
                "success": False,
                "error": str(e),
                "result": None
            }
    
    def _format_query_result(self, result: str, sql_query: str) -> str:
        """Format the SQL result for natural language presentation."""
        if not result or result.strip() == "[]":
            return "I didn't find any results for your query."
        
        # Try to extract meaningful information from the result
        lines = result.strip().split('\n')
        if len(lines) <= 1:
            return result
        
        # Format based on the type of query
        sql_lower = sql_query.lower()
        
        if 'count(' in sql_lower or 'sum(' in sql_lower or 'avg(' in sql_lower:
            # Aggregate queries
            return f"Analysis result:\n{result}"
        
        elif 'product_name' in sql_lower and 'margin_percent' in sql_lower:
            # High margin products
            return f"Here are the products with highest margins:\n{result}"
        
        elif 'order_id' in sql_lower and 'total_amount' in sql_lower:
            # Orders
            return f"Here are the orders:\n{result}"
        
        elif 'stock_quantity' in sql_lower and 'reorder_point' in sql_lower:
            # Low stock products
            return f"Products that need reordering:\n{result}"
        
        elif 'total_sold' in sql_lower or 'total_revenue' in sql_lower:
            # Product performance
            return f"Product performance:\n{result}"
        
        else:
            # Generic formatting
            return f"Query results:\n{result}"
