"""Escalation Agent - Handles complex cases requiring human intervention."""
from typing import Dict, Any
import time
from datetime import datetime

from agents.base_agent import BaseAgent, AgentResponse
from utils import logger

class EscalationAgent(BaseAgent):
    """Agent that handles escalated cases and coordinates human handoff."""

    def __init__(self):
        super().__init__(
            name="Escalation Agent",
            category="escalation",
            description="Handles complex cases requiring human agent intervention"
        )
        self.escalation_queue = []

    def process(self, message: str, context: Dict[str, Any] = None) -> AgentResponse:
        """Process escalated customer query."""
        if context is None:
            context = {}

        start_time = time.time()

        # Determine escalation priority
        priority = self._determine_priority(context)

        # Generate escalation summary
        summary = self._generate_escalation_summary(message, context)

        # Add to escalation queue
        escalation_record = {
            "ticket_id": context.get("ticket_id", "UNKNOWN"),
            "customer_id": context.get("customer_id", ""),
            "priority": priority,
            "reason": context.get("escalation_reason", "Manual escalation"),
            "summary": summary,
            "timestamp": datetime.utcnow().isoformat(),
            "status": "pending"
        }
        self.escalation_queue.append(escalation_record)

        # Generate response to customer
        response = self._generate_customer_response(context, priority)

        response_time = time.time() - start_time
        self.update_metrics(escalated=True, response_time=response_time)

        logger.info(f"EscalationAgent created ticket {escalation_record['ticket_id']} with priority {priority}")

        return AgentResponse(
            agent_name=self.name,
            response=response,
            confidence=1.0,
            intent="escalation",
            requires_escalation=True,
            escalation_reason=context.get("escalation_reason", "Complex case requiring human review"),
            metadata={
                "escalation_record": escalation_record,
                "priority": priority,
                "queue_position": len(self.escalation_queue),
                "response_time": response_time,
                **context
            }
        )

    def _determine_priority(self, context: Dict[str, Any]) -> str:
        """Determine escalation priority."""
        sentiment = context.get("sentiment", 0.0)
        reason = context.get("escalation_reason", "").lower()

        if "fraud" in reason or "security" in reason or "legal" in reason:
            return "critical"
        elif sentiment < -0.5 or "complaint" in reason:
            return "high"
        elif sentiment < -0.3:
            return "medium"
        return "low"

    def _generate_escalation_summary(self, message: str, context: Dict[str, Any]) -> str:
        """Generate summary for human agent."""
        return f"""ESCALATION SUMMARY
Ticket: {context.get('ticket_id', 'N/A')}
Customer: {context.get('customer_name', 'N/A')} ({context.get('customer_phone', 'N/A')})
Sentiment: {context.get('sentiment', 0):.2f}
Reason: {context.get('escalation_reason', 'N/A')}
Original Query: {message[:200]}...
Previous Agent: {context.get('previous_agent', 'N/A')}
"""

    def _generate_customer_response(self, context: Dict[str, Any], priority: str) -> str:
        """Generate response to customer about escalation."""
        priority_messages = {
            "critical": "Your case has been flagged as CRITICAL and assigned to our senior specialist team. You will receive a call within 15 minutes.",
            "high": "Your case has been escalated to our specialist team. Expected response time: 2 hours.",
            "medium": "Your case has been escalated to a human agent. Expected response time: 4 hours.",
            "low": "Your case has been added to our queue. A human agent will contact you within 24 hours."
        }

        return f"""I understand this requires specialized attention. {priority_messages.get(priority, priority_messages['low'])}

Your escalation reference: {context.get('ticket_id', 'N/A')}

In the meantime, you can:
- Track status in the DTDL app
- Call 121 and quote your reference number
- Email: support@dtdl.com

We apologize for any inconvenience and appreciate your patience."""

    def get_queue(self) -> list:
        """Get current escalation queue."""
        return self.escalation_queue
