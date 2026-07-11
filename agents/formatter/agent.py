"""Response Formatter Agent - Formats final response for customer."""
from typing import Dict, Any
from datetime import datetime

from agents.base_agent import BaseAgent, AgentResponse
from utils import logger

class FormatterAgent(BaseAgent):
    """Agent that formats and personalizes the final response."""

    def __init__(self):
        super().__init__(
            name="Response Formatter",
            category="general",
            description="Formats and personalizes agent responses"
        )

    def process(self, message: str, context: Dict[str, Any] = None) -> AgentResponse:
        """Format the final response."""
        if context is None:
            context = {}

        customer_name = context.get("customer_name", "Customer")
        sentiment = context.get("sentiment", 0.0)
        agent_response = context.get("agent_response", "")
        ticket_id = context.get("ticket_id", "")

        # Personalize greeting based on sentiment
        if sentiment < -0.3:
            greeting = f"Dear {customer_name}, I sincerely apologize for the inconvenience you've experienced."
        elif sentiment < 0:
            greeting = f"Hello {customer_name}, I understand your concern and I'm here to help."
        else:
            greeting = f"Hello {customer_name}, thank you for contacting DTDL!"

        # Format the response
        formatted = f"""{greeting}

{agent_response}

---
**Ticket ID:** {ticket_id}
**Status:** {context.get('status', 'In Progress')}
**Need more help?** Reply here or call 121 anytime.

Best regards,  
DTDL Customer Intelligence Platform 🤖
"""

        logger.info(f"FormatterAgent formatted response for ticket {ticket_id}")

        return AgentResponse(
            agent_name=self.name,
            response=formatted,
            confidence=1.0,
            intent="formatting",
            metadata=context
        )
