import os
import logging
from typing import List
from fastapi import FastAPI, Depends, Request, Form, Response
from fastapi.middleware.cors import CORSMiddleware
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

# --- Webhook Endpoints ---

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
        # 1️⃣ Try normal pipeline
        ticket = await ticket_service.process_new_input(session, data)

        # 2️⃣ HARD FALLBACK (CRITICAL)
        if ticket is None:
            logger.warning("⚠️ ticket_service returned None. Forcing ticket creation.")

            from models import Ticket  # adjust import if needed

            ticket = Ticket(
                source="WhatsApp",
                sender=From,
                raw_content=Body,
                external_id=MessageSid,
                priority="Medium",
                status="Open"
            )

            session.add(ticket)
            session.commit()
            session.refresh(ticket)

        logger.info(f"✅ Ticket saved with ID {ticket.id}")

        resp.message(
            f"NexusAgent: Ticket #{ticket.id} created. "
            f"Priority: {ticket.priority}. We are looking into it."
        )

    except Exception as e:
        logger.exception("❌ Error processing WhatsApp webhook")

        # LAST-RESORT RESPONSE (Twilio must always get XML)
        resp.message(
            "NexusAgent: We received your message. "
            "An agent will review it shortly."
        )

    return Response(content=str(resp), media_type="application/xml")


@app.post("/webhooks/n8n")
async def n8n_intake(payload: dict, session: Session = Depends(get_session)):
    """Generic intake endpoint for n8n.
    Payload format: { "source": "n8n", "sender": "user@example.com", "content": "issue description" }
    """
    logger.info(f"📩 Received intake from n8n: {payload}")
    
    # 1. Determine Sender first
    sender = str(payload.get("sender") or payload.get("from") or payload.get("email") or "anonymous")
    
    # 2. Greedy content detection
    raw_text = ""
    # Priority 1: Trusted keys
    content_keys = ["content", "message", "text", "body", "issue", "problem", "description", "subject"]
    for key, value in payload.items():
        if key.lower() in content_keys and value:
            raw_text = str(value)
            break
            
    # Priority 2: If found text is basically the same as sender, or too short, keep looking
    if not raw_text or len(raw_text.strip()) < 3 or raw_text.lower() == sender.lower():
        # Look for the longest string value in the payload that isn't the sender
        potential_contents = [
            str(v) for v in payload.values() 
            if isinstance(v, str) and len(v) > 2 and v.lower() != sender.lower()
        ]
        if potential_contents:
            # Pick the longest string as it's likely the actual issue description
            raw_text = max(potential_contents, key=len)
            
    # Priority 3: Final fallback to anything stringy
    if not raw_text:
        for v in payload.values():
            if isinstance(v, str) and len(v) > 0:
                raw_text = v
                break

    # 3. Validation Guardrail (No empty/junk tickets)
    if not raw_text or len(raw_text.strip()) < 5:
        logger.warning(f"🚫 Rejecting empty/short intake from {sender}")
        return {
            "status": "rejected",
            "message": "Content too short to identify an IT issue. Please provide more detail."
        }
    
    data = TicketCreateSchema(
        source=payload.get("source", "n8n"),
        sender=sender,
        raw_content=raw_text,
        external_id=str(payload.get("id", f"n8n-{os.urandom(4).hex()}"))
    )
    
    try:
        # AI Enrichment is built-in to process_new_input
        ticket = await ticket_service.process_new_input(session, data)
        
        # 4. Return Enrichment results (The AI "Brain" response)
        # This allows n8n to send a "Smart Reply" like: "I've flagged this as a Hardware issue..."
        return {
            "status": "success", 
            "ticket_id": ticket.id,
            "ai_insights": {
                "category": ticket.category,
                "priority": ticket.priority,
                "sentiment": ticket.sentiment,
                "suggested_action": "Ticket assigned to IT Dept" if ticket.priority == "High" else "Added to queue"
            },
            "message": f"NexusAgent: Ticket #{ticket.id} created. Priority: {ticket.priority}."
        }
    except Exception as e:
        logger.exception("❌ Error processing n8n intake")
        return {"status": "error", "message": "Backend processing failed"}

@app.post("/webhooks/email")
async def email_webhook(payload: dict, session: Session = Depends(get_session)):
    """Generic Email Webhook (Example for SendGrid/Mailgun)"""
    # Note: Structure depends on the provider. This is a generic mapping.
    data = TicketCreateSchema(
        source="Email",
        sender=payload.get("from", "unknown@example.com"),
        raw_content=f"Subject: {payload.get('subject', '')}\n\n{payload.get('body', '')}",
        external_id=payload.get("message_id", "unknown")
    )
    
    ticket = await ticket_service.process_new_input(session, data)
    return {"status": "success", "ticket_id": ticket.id if ticket else None}

# --- Dashboard Endpoints ---

@app.get("/tickets")
async def get_tickets(session: Session = Depends(get_session)):
    tickets = ticket_service.get_all_tickets(session)
    # Return as list of dicts to avoid issues with manual attribute mutation in SQLModel
    results = []
    for t in tickets:
        ticket_dict = t.dict()
        ticket_dict["created_at"] = t.created_at.isoformat()
        results.append(ticket_dict)
    return results

@app.get("/logs")
async def get_logs(session: Session = Depends(get_session)):
    logs = ticket_service.get_logs(session)
    return logs

@app.get("/stats")
async def get_stats(session: Session = Depends(get_session)):
    tickets = ticket_service.get_all_tickets(session)
    
    # Calculate more interesting stats for the judges
    categories = [t.category for t in tickets]
    top_category = max(set(categories), key=categories.count) if categories else "N/A"
    
    sentiments = [t.sentiment for t in tickets]
    avg_sentiment = "Negative" if sentiments.count("Negative") > (len(sentiments) * 0.4) else "Neutral"
    if sentiments.count("Positive") > (len(sentiments) * 0.5):
        avg_sentiment = "Positive"

    return {
        "total": len(tickets),
        "open": len([t for t in tickets if t.status == "Open"]),
        "resolved": len([t for t in tickets if t.status == "Resolved"]),
        "high_priority": len([t for t in tickets if t.priority == "High"]),
        "top_category": top_category,
        "avg_sentiment": avg_sentiment
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
