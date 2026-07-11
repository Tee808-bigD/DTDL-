"""Billing Agent - Handles billing-related customer queries."""
from typing import Dict, Any
from datetime import datetime
import time

from agents.base_agent import BaseAgent, AgentResponse
from utils import logger

class BillingAgent(BaseAgent):
    """Specialized agent for billing, payments, and plan-related queries."""

    def __init__(self):
        super().__init__(
            name="Billing Agent",
            category="billing",
            description="Handles billing, payment, and plan queries"
        )

    def process(self, message: str, context: Dict[str, Any] = None) -> AgentResponse:
        """Process billing-related customer query."""
        if context is None:
            context = {}

        start_time = time.time()

        # Retrieve relevant knowledge
        knowledge = self.retrieve_knowledge(message)

        # Generate RAG-based response
        rag_response = self.generate_rag_response(message)

        # Check for specific billing actions
        action = self._detect_action(message)

        response = rag_response
        if action:
            response += f"\n\n**Action Required:** {action}"

        # Determine if escalation needed
        requires_escalation = "dispute" in message.lower() and "not resolved" in message.lower()

        response_time = time.time() - start_time
        self.update_metrics(resolved=not requires_escalation, escalated=requires_escalation, response_time=response_time)

        logger.info(f"BillingAgent processed query in {response_time:.2f}s")

        return AgentResponse(
            agent_name=self.name,
            response=response,
            confidence=0.85,
            intent="billing",
            requires_escalation=requires_escalation,
            escalation_reason="Billing dispute requires human review" if requires_escalation else "",
            metadata={
                "knowledge_used": len(knowledge),
                "action": action,
                "response_time": response_time,
                **context
            }
        )

    def _detect_action(self, message: str) -> str:
        """Detect specific billing action requested."""
        msg_lower = message.lower()
        actions = []

        if "pay" in msg_lower or "payment" in msg_lower:
            actions.append("Guide customer to payment options")
        if "dispute" in msg_lower or "wrong" in msg_lower:
            actions.append("Initiate bill dispute process")
        if "plan" in msg_lower and ("change" in msg_lower or "upgrade" in msg_lower or "downgrade" in msg_lower):
            actions.append("Present plan comparison and change options")
        if "refund" in msg_lower:
            actions.append("Check refund eligibility and process")

        return "; ".join(actions) if actions else ""
