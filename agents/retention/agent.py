"""Retention Agent - Handles customer retention and churn prevention."""
from typing import Dict, Any
import time

from agents.base_agent import BaseAgent, AgentResponse
from utils import logger

class RetentionAgent(BaseAgent):
    """Specialized agent for customer retention and loyalty."""

    def __init__(self):
        super().__init__(
            name="Retention Agent",
            category="retention",
            description="Handles customer retention, offers, and churn prevention"
        )

    def process(self, message: str, context: Dict[str, Any] = None) -> AgentResponse:
        """Process retention-related customer query."""
        if context is None:
            context = {}

        start_time = time.time()

        # Retrieve relevant knowledge
        knowledge = self.retrieve_knowledge(message)

        # Generate RAG-based response
        rag_response = self.generate_rag_response(message)

        # Generate personalized retention offer
        offer = self._generate_retention_offer(context)

        response = f"{rag_response}\n\n**Special Offer for You:**\n{offer}"

        # Port out requests always need human touch
        requires_escalation = "port" in message.lower() and "out" in message.lower()

        response_time = time.time() - start_time
        self.update_metrics(resolved=not requires_escalation, escalated=requires_escalation, response_time=response_time)

        logger.info(f"RetentionAgent processed query in {response_time:.2f}s")

        return AgentResponse(
            agent_name=self.name,
            response=response,
            confidence=0.82,
            intent="retention",
            requires_escalation=requires_escalation,
            escalation_reason="Port-out request requires retention specialist" if requires_escalation else "",
            metadata={
                "knowledge_used": len(knowledge),
                "retention_offer": offer,
                "response_time": response_time,
                **context
            }
        )

    def _generate_retention_offer(self, context: Dict[str, Any]) -> str:
        """Generate personalized retention offer."""
        sentiment = context.get("sentiment", 0.0)

        if sentiment < -0.3:
            return """- **Immediate:** 20% discount on next 3 months' bill
- **Data Boost:** Double your daily data for 30 days at no extra cost
- **OTT Bundle:** Free Netflix + Amazon Prime for 3 months
- **Priority Support:** Dedicated retention specialist
- **Device Offer:** Upgrade to latest 5G device at 50% off"""
        elif sentiment < 0:
            return """- **Loyalty Discount:** 10% off monthly bill
- **Extra Data:** 50% more data on current plan
- **Family Benefit:** Add family member at 30% discount
- **Referral Bonus:** Rs. 200 bill credit for each referral"""
        else:
            return """- **Loyalty Rewards:** Check DTDL app for personalized offers
- **Plan Optimization:** We can analyze your usage and suggest the best plan
- **Exclusive Access:** Early access to new features and plans"""
