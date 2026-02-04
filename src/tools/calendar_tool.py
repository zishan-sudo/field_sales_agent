"""Mock calendar tool for scheduling and availability checks."""

from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

from .base_tool import BaseTool
from ..utils.logger import get_logger

logger = get_logger(__name__)


class CalendarTool(BaseTool):
    """Mock calendar tool for scheduling and availability checks."""
    
    def __init__(self):
        super().__init__(
            name="check_calendar",
            description="Useful for checking availability and suggesting meeting times. Input should be a request about scheduling or availability."
        )
        
        # Mock calendar data
        self.mock_events = [
            {
                "title": "Team Meeting",
                "date": (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d"),
                "time": "10:00 AM",
                "duration": "1 hour",
                "type": "internal"
            },
            {
                "title": "Client Call - TechCorp",
                "date": (datetime.now() + timedelta(days=2)).strftime("%Y-%m-%d"),
                "time": "2:00 PM",
                "duration": "30 minutes",
                "type": "client"
            },
            {
                "title": "Product Demo",
                "date": (datetime.now() + timedelta(days=3)).strftime("%Y-%m-%d"),
                "time": "11:00 AM",
                "duration": "45 minutes",
                "type": "demo"
            }
        ]
    
    async def execute(self, query: str, **kwargs) -> Dict[str, Any]:
        """Execute calendar-related queries."""
        try:
            if not self.validate_query(query):
                return {
                    "success": False,
                    "error": "Invalid query",
                    "result": None
                }
            
            logger.info(f"Executing calendar query: {query}")
            
            query_lower = query.lower()
            
            if "available" in query_lower or "free" in query_lower:
                result = self._check_availability(query)
            elif "schedule" in query_lower or "book" in query_lower:
                result = self._suggest_times(query)
            elif "today" in query_lower or "tomorrow" in query_lower:
                result = self._get_day_schedule(query)
            else:
                result = self._general_calendar_info(query)
            
            return {
                "success": True,
                "query": query,
                "result": result,
                "metadata": {
                    "tool": "calendar_tool",
                    "type": "mock"
                }
            }
            
        except Exception as e:
            logger.error(f"Error executing calendar query: {e}")
            return {
                "success": False,
                "error": str(e),
                "result": None
            }
    
    def _check_availability(self, query: str) -> str:
        """Check availability for a specific time."""
        today = datetime.now().strftime("%Y-%m-%d")
        tomorrow = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
        
        # Check for conflicts with mock events
        conflicts = []
        for event in self.mock_events:
            if event["date"] in [today, tomorrow]:
                conflicts.append(f"{event['title']} on {event['date']} at {event['time']}")
        
        if conflicts:
            return f"You have the following scheduled: {', '.join(conflicts)}. Other times are available."
        else:
            return "You're available! Your schedule is clear for today and tomorrow."
    
    def _suggest_times(self, query: str) -> str:
        """Suggest available meeting times."""
        suggestions = [
            "Tomorrow at 9:00 AM for 30 minutes",
            "Tomorrow at 3:00 PM for 1 hour",
            f"{(datetime.now() + timedelta(days=2)).strftime('%A')} at 10:00 AM for 45 minutes",
            f"{(datetime.now() + timedelta(days=2)).strftime('%A')} at 2:30 PM for 30 minutes"
        ]
        
        return f"Here are some available times: {', '.join(suggestions)}."
    
    def _get_day_schedule(self, query: str) -> str:
        """Get schedule for today or tomorrow."""
        today = datetime.now().strftime("%Y-%m-%d")
        tomorrow = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
        
        target_date = tomorrow if "tomorrow" in query.lower() else today
        day_name = "Tomorrow" if "tomorrow" in query.lower() else "Today"
        
        day_events = [event for event in self.mock_events if event["date"] == target_date]
        
        if day_events:
            event_list = []
            for event in day_events:
                event_list.append(f"{event['time']} - {event['title']} ({event['duration']})")
            
            return f"{day_name}'s schedule: {', '.join(event_list)}."
        else:
            return f"{day_name}'s schedule is clear."
    
    def _general_calendar_info(self, query: str) -> str:
        """Provide general calendar information."""
        upcoming_events = self.mock_events[:3]  # Next 3 events
        event_list = []
        
        for event in upcoming_events:
            event_list.append(f"{event['title']} on {event['date']} at {event['time']}")
        
        return f"Upcoming events: {', '.join(event_list)}. You can ask me about specific times or availability."
