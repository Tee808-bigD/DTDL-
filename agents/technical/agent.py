"""Technical Agent - Handles technical and network-related queries."""
from typing import Dict, Any
import time

from agents.base_agent import BaseAgent, AgentResponse
from utils import logger

class TechnicalAgent(BaseAgent):
    """Specialized agent for technical support and network issues."""

    def __init__(self):
        super().__init__(
            name="Technical Agent",
            category="technical",
            description="Handles network, device, and technical support queries"
        )

    def process(self, message: str, context: Dict[str, Any] = None) -> AgentResponse:
        """Process technical customer query."""
        if context is None:
            context = {}

        start_time = time.time()

        # Retrieve relevant knowledge
        knowledge = self.retrieve_knowledge(message)

        # Generate RAG-based response
        rag_response = self.generate_rag_response(message)

        # Add troubleshooting steps
        troubleshooting = self._generate_troubleshooting(message)

        response = f"{rag_response}\n\n**Troubleshooting Steps:**\n{troubleshooting}"

        # Check if issue requires escalation (complex technical issues)
        requires_escalation = any(word in message.lower() for word in ["fraud", "hacked", "unauthorized", "security"])

        response_time = time.time() - start_time
        self.update_metrics(resolved=not requires_escalation, escalated=requires_escalation, response_time=response_time)

        logger.info(f"TechnicalAgent processed query in {response_time:.2f}s")

        return AgentResponse(
            agent_name=self.name,
            response=response,
            confidence=0.88,
            intent="technical",
            requires_escalation=requires_escalation,
            escalation_reason="Security-related issue requires specialized team" if requires_escalation else "",
            metadata={
                "knowledge_used": len(knowledge),
                "troubleshooting_steps": troubleshooting,
                "response_time": response_time,
                **context
            }
        )

    def _generate_troubleshooting(self, message: str) -> str:
        """Generate troubleshooting steps based on issue."""
        msg_lower = message.lower()
        steps = []

        if "no signal" in msg_lower or "network" in msg_lower:
            steps = [
                "1. Check if your area has network coverage (DTDL app > Coverage Map)",
                "2. Restart your device",
                "3. Check SIM card is properly inserted",
                "4. Try manual network selection in Settings",
                "5. If issue persists, report via app or call 121"
            ]
        elif "slow" in msg_lower or "speed" in msg_lower:
            steps = [
                "1. Run a speed test at fast.com",
                "2. Check your data usage limit in DTDL app",
                "3. Close background apps consuming data",
                "4. Clear browser cache and cookies",
                "5. Try during off-peak hours (avoid 7-10 PM)"
            ]
        elif "sim" in msg_lower:
            steps = [
                "1. Clean SIM card contacts gently",
                "2. Reinsert SIM card properly",
                "3. Try SIM in another phone to isolate issue",
                "4. Check for SIM damage",
                "5. Visit DTDL store for replacement if needed"
            ]
        else:
            steps = [
                "1. Restart your device",
                "2. Check for software updates",
                "3. Verify APN settings (dtdl.internet)",
                "4. Check if mobile data is enabled",
                "5. Contact technical support if issue persists"
            ]

        return "\n".join(steps)
