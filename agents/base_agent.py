"""Base agent class for DTDL Customer Intelligence Platform."""
from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
from dataclasses import dataclass
from datetime import datetime
import uuid

from utils import logger, generate_ticket_id
from rag_knowledge_base import get_knowledge_base

@dataclass
class AgentResponse:
    """Standardized agent response."""
    agent_name: str
    response: str
    confidence: float
    intent: str
    requires_escalation: bool = False
    escalation_reason: str = ""
    metadata: Dict[str, Any] = None

    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}

class BaseAgent(ABC):
    """Base class for all specialized agents."""

    def __init__(self, name: str, category: str, description: str = ""):
        self.name = name
        self.category = category
        self.description = description
        self.knowledge_base = get_knowledge_base(category)
        self.metrics = {
            "tickets_handled": 0,
            "tickets_resolved": 0,
            "tickets_escalated": 0,
            "avg_response_time": 0.0
        }
        logger.info(f"Initialized {name} agent")

    @abstractmethod
    def process(self, message: str, context: Dict[str, Any] = None) -> AgentResponse:
        """Process a customer message and return a response."""
        pass

    def retrieve_knowledge(self, query: str) -> List[Dict[str, Any]]:
        """Retrieve relevant knowledge for the query."""
        return self.knowledge_base.query(query, k=3)

    def generate_rag_response(self, query: str) -> str:
        """Generate response using RAG."""
        return self.knowledge_base.generate_response(query)

    def update_metrics(self, resolved: bool = False, escalated: bool = False, response_time: float = 0.0):
        """Update agent metrics."""
        self.metrics["tickets_handled"] += 1
        if resolved:
            self.metrics["tickets_resolved"] += 1
        if escalated:
            self.metrics["tickets_escalated"] += 1

        # Update average response time
        n = self.metrics["tickets_handled"]
        self.metrics["avg_response_time"] = (
            (self.metrics["avg_response_time"] * (n - 1) + response_time) / n
        )

    def get_metrics(self) -> Dict[str, Any]:
        """Get agent performance metrics."""
        return {
            "agent_name": self.name,
            "category": self.category,
            **self.metrics
        }
