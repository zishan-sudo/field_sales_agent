"""Base tool interface for the field sales agent."""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional


class BaseTool(ABC):
    """Base class for all tools in the system."""
    
    def __init__(self, name: str, description: str):
        self.name = name
        self.description = description
    
    @abstractmethod
    async def execute(self, query: str, **kwargs) -> Dict[str, Any]:
        """
        Execute the tool's main functionality.
        
        Args:
            query: Natural language query or input
            **kwargs: Additional parameters
            
        Returns:
            Dict with result and metadata
        """
        pass
    
    def validate_query(self, query: str) -> bool:
        """Validate if the query is appropriate for this tool."""
        return bool(query and query.strip())
    
    def format_result(self, result: Any) -> str:
        """Format the result for presentation."""
        if isinstance(result, str):
            return result
        elif isinstance(result, dict):
            return str(result)
        else:
            return str(result)
