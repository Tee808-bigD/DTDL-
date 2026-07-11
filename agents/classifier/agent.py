"""Classifier Agent - Determines customer intent and routes to appropriate agent."""
from typing import Dict, Any
import re

from agents.base_agent import BaseAgent, AgentResponse
from config import INTENT_CATEGORIES, ESCALATION_SENTIMENT_THRESHOLD
from utils import logger

class ClassifierAgent(BaseAgent):
    """Agent that classifies customer intent using keyword matching and rules."""

    INTENT_KEYWORDS = {
        "billing": ["bill", "payment", "charge", "invoice", "due", "amount", "paid", "refund", "dispute", "plan", "cost", "price", "money", "rs.", "rupees", "overcharge"],
        "technical": ["network", "signal", "internet", "speed", "slow", "connection", "data", "4g", "5g", "wifi", "apn", "sim", "device", "phone", "not working", "broken", "issue", "problem"],
        "retention": ["cancel", "port", "switch", "leave", "quit", "unhappy", "disappointed", "better offer", "competitor", "jio", "airtel", "vi", "offer", "discount", "loyalty", "reward"],
        "sales": ["new", "buy", "purchase", "plan", "upgrade", "add", "connection", "family", "device", "phone", "offer", "deal"],
        "escalation": ["manager", "supervisor", "complaint", "fraud", "cheat", "scam", "legal", "consumer court", "tra", "dot", "ombudsman"]
    }

    def __init__(self):
        super().__init__(
            name="Intent Classifier",
            category="general",
            description="Classifies customer intent and routes to specialized agents"
        )

    def process(self, message: str, context: Dict[str, Any] = None) -> AgentResponse:
        """Classify customer intent from message."""
        if context is None:
            context = {}

        message_lower = message.lower()

        # Score each intent category
        scores = {}
        for intent, keywords in self.INTENT_KEYWORDS.items():
            score = sum(1 for kw in keywords if kw in message_lower)
            scores[intent] = score

        # Determine primary intent
        if max(scores.values()) == 0:
            primary_intent = "general"
            confidence = 0.5
        else:
            primary_intent = max(scores, key=scores.get)
            total_score = sum(scores.values())
            confidence = scores[primary_intent] / total_score if total_score > 0 else 0.5

        # Check for escalation triggers
        sentiment = context.get("sentiment", 0.0)
        requires_escalation = (
            sentiment < ESCALATION_SENTIMENT_THRESHOLD or
            primary_intent == "escalation" or
            confidence < 0.3
        )

        escalation_reason = ""
        if requires_escalation:
            if sentiment < ESCALATION_SENTIMENT_THRESHOLD:
                escalation_reason = "Negative sentiment detected"
            elif primary_intent == "escalation":
                escalation_reason = "Customer explicitly requested escalation"
            elif confidence < 0.3:
                escalation_reason = "Low classification confidence"

        logger.info(f"Classified intent: {primary_intent} (confidence: {confidence:.2f})")

        return AgentResponse(
            agent_name=self.name,
            response=f"Intent classified as: {primary_intent}",
            confidence=confidence,
            intent=primary_intent,
            requires_escalation=requires_escalation,
            escalation_reason=escalation_reason,
            metadata={
                "intent_scores": scores,
                "sentiment": sentiment,
                **context
            }
        )
