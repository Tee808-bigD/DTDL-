"""FastAPI backend for DTDL Customer Intelligence Platform."""
from fastapi import FastAPI, HTTPException, Depends, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from datetime import datetime
import uvicorn

from config import APP_NAME, API_HOST, API_PORT, DEBUG
from orchestrator import get_orchestrator, AgentOrchestrator
from models import get_db, CustomerTicket, TicketStatus, AgentMetrics
from rag_knowledge_base import get_knowledge_base
from utils import logger, sanitize_input

# Initialize FastAPI app
app = FastAPI(
    title="DTDL Customer Intelligence Platform API",
    description="Multi-agent AI system for telecom customer support",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models
class CustomerMessage(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000, description="Customer message")
    customer_id: Optional[str] = Field(None, description="Customer ID (optional)")
    customer_name: Optional[str] = Field("Customer", description="Customer name")
    customer_phone: Optional[str] = Field(None, description="Customer phone number")

class ProcessResponse(BaseModel):
    success: bool
    ticket_id: str
    customer_id: str
    intent: str
    confidence: float
    sentiment: float
    status: str
    priority: str
    response: str
    requires_escalation: bool
    escalation_reason: Optional[str]
    processing_time: float
    timestamp: str

class TicketUpdate(BaseModel):
    status: Optional[str] = None
    priority: Optional[str] = None
    response: Optional[str] = None

class KnowledgeBaseAdd(BaseModel):
    category: str = Field(..., description="Knowledge base category")
    documents: List[Dict[str, str]] = Field(..., description="List of documents")

# Health check
@app.get("/health", tags=["Health"])
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": APP_NAME,
        "version": "1.0.0",
        "timestamp": datetime.utcnow().isoformat()
    }

# Process customer message
@app.post("/api/v1/process", response_model=ProcessResponse, tags=["Customer Support"])
async def process_message(message: CustomerMessage):
    """
    Process a customer message through the multi-agent pipeline.

    - **message**: The customer message
    - **customer_id**: Optional customer ID
    - **customer_name**: Optional customer name
    - **customer_phone**: Optional phone number
    """
    try:
        orchestrator = get_orchestrator()

        customer_context = {
            "customer_id": message.customer_id,
            "customer_name": sanitize_input(message.customer_name),
            "customer_phone": message.customer_phone
        }

        result = orchestrator.process_message(
            message=sanitize_input(message.message),
            customer_context=customer_context
        )

        if not result["success"]:
            raise HTTPException(status_code=500, detail=result.get("error", "Processing failed"))

        return ProcessResponse(**result)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"API error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Get ticket by ID
@app.get("/api/v1/tickets/{ticket_id}", tags=["Tickets"])
async def get_ticket(ticket_id: str, db=Depends(get_db)):
    """Get ticket details by ticket ID."""
    ticket = db.query(CustomerTicket).filter(CustomerTicket.ticket_id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")

    return {
        "ticket_id": ticket.ticket_id,
        "customer_id": ticket.customer_id,
        "customer_name": ticket.customer_name,
        "message": ticket.message,
        "intent": ticket.intent,
        "confidence": ticket.confidence,
        "sentiment": ticket.sentiment,
        "status": ticket.status.value,
        "priority": ticket.priority.value,
        "assigned_agent": ticket.assigned_agent,
        "response": ticket.response,
        "created_at": ticket.created_at.isoformat(),
        "updated_at": ticket.updated_at.isoformat()
    }

# List tickets
@app.get("/api/v1/tickets", tags=["Tickets"])
async def list_tickets(
    status: Optional[str] = None,
    intent: Optional[str] = None,
    limit: int = 50,
    offset: int = 0,
    db=Depends(get_db)
):
    """List customer tickets with optional filtering."""
    query = db.query(CustomerTicket)

    if status:
        query = query.filter(CustomerTicket.status == status)
    if intent:
        query = query.filter(CustomerTicket.intent == intent)

    total = query.count()
    tickets = query.order_by(CustomerTicket.created_at.desc()).offset(offset).limit(limit).all()

    return {
        "total": total,
        "limit": limit,
        "offset": offset,
        "tickets": [
            {
                "ticket_id": t.ticket_id,
                "customer_id": t.customer_id,
                "customer_name": t.customer_name,
                "intent": t.intent,
                "status": t.status.value,
                "priority": t.priority.value,
                "created_at": t.created_at.isoformat()
            }
            for t in tickets
        ]
    }

# Update ticket
@app.patch("/api/v1/tickets/{ticket_id}", tags=["Tickets"])
async def update_ticket(ticket_id: str, update: TicketUpdate, db=Depends(get_db)):
    """Update ticket status or priority."""
    ticket = db.query(CustomerTicket).filter(CustomerTicket.ticket_id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")

    if update.status:
        ticket.status = update.status
    if update.priority:
        ticket.priority = update.priority
    if update.response:
        ticket.response = update.response

    db.commit()
    db.refresh(ticket)

    return {"message": "Ticket updated", "ticket_id": ticket_id}

# System statistics
@app.get("/api/v1/stats", tags=["Analytics"])
async def get_stats():
    """Get system-wide statistics and agent metrics."""
    orchestrator = get_orchestrator()
    return orchestrator.get_system_stats()

# Knowledge base management
@app.post("/api/v1/knowledge-base/{category}", tags=["Knowledge Base"])
async def add_to_knowledge_base(category: str, data: KnowledgeBaseAdd):
    """Add documents to a knowledge base category."""
    try:
        kb = get_knowledge_base(category)
        kb.add_documents(data.documents)
        return {"message": f"Added {len(data.documents)} documents to {category}", "category": category}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/v1/knowledge-base/{category}", tags=["Knowledge Base"])
async def query_knowledge_base(category: str, query: str, k: int = 3):
    """Query a knowledge base category."""
    try:
        kb = get_knowledge_base(category)
        results = kb.query(query, k=k)
        return {"category": category, "query": query, "results": results}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/v1/knowledge-base/{category}/stats", tags=["Knowledge Base"])
async def get_kb_stats(category: str):
    """Get knowledge base statistics."""
    kb = get_knowledge_base(category)
    return kb.get_stats()

# Escalation queue
@app.get("/api/v1/escalations", tags=["Escalations"])
async def get_escalation_queue():
    """Get current escalation queue."""
    orchestrator = get_orchestrator()
    return {
        "queue": orchestrator.escalation_agent.get_queue(),
        "count": len(orchestrator.escalation_agent.get_queue())
    }

# Dashboard analytics
@app.get("/api/v1/analytics/dashboard", tags=["Analytics"])
async def get_dashboard_analytics(db=Depends(get_db)):
    """Get analytics data for the dashboard."""
    total_tickets = db.query(CustomerTicket).count()
    resolved = db.query(CustomerTicket).filter(CustomerTicket.status == TicketStatus.RESOLVED).count()
    escalated = db.query(CustomerTicket).filter(CustomerTicket.status == TicketStatus.ESCALATED).count()
    open_tickets = db.query(CustomerTicket).filter(CustomerTicket.status == TicketStatus.OPEN).count()

    # Intent distribution
    intents = {}
    for intent in ["billing", "technical", "retention", "sales", "general", "escalation"]:
        count = db.query(CustomerTicket).filter(CustomerTicket.intent == intent).count()
        intents[intent] = count

    # Priority distribution
    priorities = {}
    for priority in ["low", "medium", "high", "critical"]:
        count = db.query(CustomerTicket).filter(CustomerTicket.priority == priority).count()
        priorities[priority] = count

    return {
        "total_tickets": total_tickets,
        "resolved": resolved,
        "escalated": escalated,
        "open_tickets": open_tickets,
        "resolution_rate": round(resolved / total_tickets * 100, 1) if total_tickets > 0 else 0,
        "escalation_rate": round(escalated / total_tickets * 100, 1) if total_tickets > 0 else 0,
        "intents": intents,
        "priorities": priorities,
        "timestamp": datetime.utcnow().isoformat()
    }

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=API_HOST,
        port=API_PORT,
        reload=DEBUG,
        log_level="info"
    )
