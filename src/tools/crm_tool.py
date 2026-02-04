"""CRM text-to-SQL tool for querying customer data."""

from typing import Any, Dict

from langchain_community.utilities import SQLDatabase
from langchain_core.prompts import PromptTemplate
from langchain_core.language_models import BaseLanguageModel
from langchain_community.tools.sql_database.tool import QuerySQLDataBaseTool

from .base_tool import BaseTool
from ..utils.logger import get_logger

logger = get_logger(__name__)


class CRMTool(BaseTool):
    """Text-to-SQL tool for querying CRM database."""
    
    def __init__(self, db_path: str, llm: BaseLanguageModel):
        super().__init__(
            name="query_crm_database",
            description="Useful for querying the CRM database to get information about customers, contacts, opportunities, and sales notes. Input should be a natural language question about customer data."
        )
        
        self.db = SQLDatabase.from_uri(f"sqlite:///{db_path}")
        self.llm = llm
        self.execute_query = QuerySQLDataBaseTool(db=self.db)
        
        # Simple SQL generation prompt
        self.sql_prompt = PromptTemplate.from_template(
            """You are a SQL expert. Convert the following natural language question to a SQLite SQL query.

Database Schema:
- accounts: account_id, company_name, industry, annual_revenue, employee_count, region, churn_risk_score, last_contact_date, account_status, assigned_rep
- contacts: contact_id, account_id, first_name, last_name, title, email, phone, decision_maker
- opportunities: opportunity_id, account_id, opportunity_name, stage, amount, probability, close_date
- sales_notes: note_id, account_id, contact_id, note_date, note_type, note_text, next_steps, sentiment

Rules:
1. Only use SELECT statements
2. Use proper JOIN syntax
3. Include LIMIT 10 unless otherwise specified
4. For date calculations, use julianday('now') - julianday(date_column)

Question: {question}

SQL Query:"""
        )
    
    async def execute(self, query: str, **kwargs) -> Dict[str, Any]:
        """Execute a natural language query against the CRM database."""
        try:
            if not self.validate_query(query):
                return {
                    "success": False,
                    "error": "Invalid query",
                    "result": None
                }
            
            logger.info(f"Executing CRM query: {query}")
            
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
                    "tool": "crm_tool",
                    "database": "crm.db"
                }
            }
            
        except Exception as e:
            logger.error(f"Error executing CRM query: {e}")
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
        
        if 'count(' in sql_lower:
            return f"Found {result} records."
        
        elif 'company_name' in sql_lower and 'churn_risk_score' in sql_lower:
            # High churn risk accounts
            return f"Here are the accounts with high churn risk:\n{result}"
        
        elif 'opportunity_name' in sql_lower:
            # Opportunities
            return f"Here are the opportunities:\n{result}"
        
        elif 'first_name' in sql_lower and 'last_name' in sql_lower:
            # Contacts
            return f"Here are the contacts:\n{result}"
        
        else:
            # Generic formatting
            return f"Query results:\n{result}"
