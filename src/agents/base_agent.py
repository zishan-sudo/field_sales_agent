"""Base agent class for the field sales agent."""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional

from langchain_core.language_models import BaseLanguageModel

from ..utils.logger import get_logger

logger = get_logger(__name__)


class BaseAgent(ABC):
    """Base class for all agents in the system."""
    
    def __init__(self, llm: BaseLanguageModel, tools: List[Any] = None, memory=None):
        """
        Initialize the base agent.
        
        Args:
            llm: Language model for the agent
            tools: List of tools available to the agent
            memory: Memory system for the agent
        """
        self.llm = llm
        self.tools = tools or []
        self.memory = memory
    
    @abstractmethod
    async def execute(self, query: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Execute the agent's main workflow.
        
        Args:
            query: User's natural language query
            context: Additional context (user_id, session_id, etc.)
        
        Returns:
            Dict with agent response and metadata
        """
        pass
    
    @abstractmethod
    def get_system_prompt(self) -> str:
        """Return the system prompt for this agent."""
        pass
    
    def format_response(self, data: Dict[str, Any]) -> str:
        """Format agent output for voice/text presentation."""
        if isinstance(data, str):
            return data
        elif isinstance(data, dict):
            # Try to find the main response field
            for key in ['response', 'result', 'output', 'answer']:
                if key in data:
                    return str(data[key])
            return str(data)
        else:
            return str(data)
    
    def validate_input(self, query: str) -> bool:
        """Validate if the input is appropriate for this agent."""
        return bool(query and query.strip())
    
    def log_execution(self, query: str, result: Dict[str, Any]):
        """Log the execution for debugging."""
        logger.info(f"Agent {self.__class__.__name__} executed query: {query}")
        logger.debug(f"Result: {result}")
