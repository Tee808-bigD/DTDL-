"""Ingestion Agent - First point of contact for customer messages."""
from typing import Dict, Any
from datetime import datetime

from agents.base_agent import BaseAgent, AgentResponse
from utils import logger, calculate_sentiment, generate_ticket_id, generate_customer_id

class IngestionAgent(BaseAgent):
    """Agent responsible for ingesting and preprocessing customer messages."""

    def __init__(self):
        super().__init__(
            name="Ingestion Agent",
            category="general",
            description="Initial processing of customer messages"
        )

    def process(self, message: str, context: Dict[str, Any] = None) -> AgentResponse:
        """Process incoming customer message."""
        if context is None:
            context = {}

        # Preprocess message
        customer_id = context.get("customer_id", generate_customer_id())
        customer_name = context.get("customer_name", "Customer")
        customer_phone = context.get("customer_phone", "")

        # Calculate sentiment
        sentiment = calculate_sentiment(message)

        # Generate ticket ID
        ticket_id = generate_ticket_id()

        # Create enriched context
        enriched_context = {
            "ticket_id": ticket_id,
            "customer_id": customer_id,
            "customer_name": customer_name,
            "customer_phone": customer_phone,
            "original_message": message,
            "sentiment": sentiment,
            "timestamp": datetime.utcnow().isoformat(),
            **context
        }

        logger.info(f"Ingested ticket {ticket_id} for customer {customer_id}")

        return AgentResponse(
            agent_name=self.name,
            response="Message ingested successfully",
            confidence=1.0,
            intent="ingestion",
            metadata=enriched_context
        )
