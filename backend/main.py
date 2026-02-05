import os
import logging
from typing import List
from uuid import uuid4

from fastapi import FastAPI, Depends, Request, Form, Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlmodel import Session
from twilio.twiml.messaging_response import MessagingResponse

from database import init_db, get_session
from schemas import TicketCreateSchema, TicketResponse
from services.ticket_service import ticket_service

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="NexusAgent API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def on_startup():
    init_db()

@app.get("/")
async def root():
    return {"message": "NexusAgent API is running"}

# ------------------------------------------------------------------
# Webhook Endpoints
# ------------------------------------------------------------------

@app.post("/webhooks/whatsapp")
async def whatsapp_webhook(
    From: str = Form(...),
    Body: str = Form(...),
    MessageSid: str = Form(...),
    session: Session = Depends(get_session)
):
    logger.info(f"📩 WhatsApp message from {From}: {Body}")

    data = TicketCreateSchema(
        source="WhatsApp",
        sender=From,
        raw_content=Body,
        external_id=MessageSid
    )

    resp = MessagingResponse()

    try:
        ticket = await ticket_service.process_new_input(session, data)

        if ticket:
            logger.info(f"✅ Ticket saved with ID {ticket.id}")
            resp.message(
                f"NexusAgent: Ticket #{ticket.id} created. "
                f"Priority: {ticket.priority}. We are looking into it."
            )
        else:
            resp.message("NexusAgent: We received your request and are processing it.")

    except Exception:
        logger.exception("❌ Error processing WhatsApp webhook")
        resp.message("NexusAgent: We received your message. An agent will review it shortly.")

    return Response(content=str(resp), media_type="application/xml")


@app.post("/webhooks/generic")
async def generic_webhook(
    payload: TicketCreateSchema,
    session: Session = Depends(get_session)
):
    logger.info(f"📩 Generic webhook received from {payload.source}")
    ticket = await ticket_service.process_new_input(session, payload)
    return {
        "status": "success",
        "ticket_id": ticket.id if ticket else None,
        "message": "Ticket processed successfully"
    }


@app.post("/webhooks/email")
async def email_webhook(payload: dict, session: Session = Depends(get_session)):
    data = TicketCreateSchema(
        source="Email",
        sender=payload.get("from", "unknown@example.com"),
        raw_content=f"Subject: {payload.get('subject', '')}\n\n{payload.get('body', '')}",
        external_id=payload.get("message_id", "unknown")
    )

    ticket = await ticket_service.process_new_input(session, data)
    return {"status": "success", "ticket_id": ticket.id if ticket else None}

# ------------------------------------------------------------------
# ✅ NEW: Email REST API (used by n8n / Gmail)
# ------------------------------------------------------------------

class EmailTicketRequest(BaseModel):
    email: str
    subject: str
    description: str


@app.post("/api/tickets")
async def create_email_ticket(
    payload: EmailTicketRequest,
    session: Session = Depends(get_session)
):
    data = TicketCreateSchema(
        source="Email",
        sender=payload.email,
        raw_content=f"Subject: {payload.subject}\n\n{payload.description}",
        external_id=str(uuid4())
    )

    ticket = await ticket_service.process_new_input(session, data)

    return {
        "status": "success",
        "ticket_id": ticket.id if ticket else None
    }

# ------------------------------------------------------------------
# Dashboard Endpoints
# ------------------------------------------------------------------

@app.get("/tickets", response_model=List[TicketResponse])
async def get_tickets(session: Session = Depends(get_session)):
    tickets = ticket_service.get_all_tickets(session)
    for t in tickets:
        t.created_at = t.created_at.isoformat()
    return tickets


@app.get("/logs")
async def get_logs(session: Session = Depends(get_session)):
    return ticket_service.get_logs(session)


@app.get("/stats")
async def get_stats(session: Session = Depends(get_session)):
    tickets = ticket_service.get_all_tickets(session)
    return {
        "total": len(tickets),
        "open": len([t for t in tickets if t.status == "Open"]),
        "resolved": len([t for t in tickets if t.status == "Resolved"]),
        "high_priority": len([t for t in tickets if t.priority == "High"])
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
