from sqlmodel import Session, select
from models import Ticket, LogEntry
from schemas import TicketCreateSchema, AIExtractionResult
from services.ai_service import ai_service
from datetime import datetime

class TicketService:
    async def process_new_input(self, session: Session, data: TicketCreateSchema):
        # 1. Log Ingestion
        log_ingest = LogEntry(
            event_type="Ingestion",
            status="Success",
            message=f"Received input from {data.source}",
            details=f"Sender: {data.sender} | Raw Content: {data.raw_content[:200]}"
        )
        session.add(log_ingest)
        session.commit()

        # 2. AI Extraction
        extraction = None
        try:
            extraction = await ai_service.extract_issue_details(data.raw_content)
        except Exception as e:
            print(f"Critial AI Extraction Error: {e}")

        if not extraction or not extraction.is_valid_it_request:
            log_ai = LogEntry(
                ticket_id=None,
                event_type="AI_Extraction",
                status="Failed",
                message="AI extraction failed or request flagged as non-IT. Creating generic ticket.",
                details=str(extraction) if extraction else "AI Service Error (Gemini Key may be missing)"
            )
            session.add(log_ai)
            session.commit()
            
            # Create a basic ticket anyway if it's from a trusted source
            new_ticket = Ticket(
                external_id=data.external_id,
                source=data.source,
                sender=data.sender,
                raw_content=data.raw_content,
                category="General",
                description=data.raw_content[:100] if data.raw_content else "No issue summary provided (Check logs)",
                priority="Medium",
                sentiment="Neutral",
                status="Open"
            )
        else:
            log_ai = LogEntry(
                event_type="AI_Extraction",
                status="Success",
                message="Extracted ticket details",
                details=extraction.json()
            )
            session.add(log_ai)
            
            new_ticket = Ticket(
                external_id=data.external_id,
                source=data.source,
                sender=data.sender,
                raw_content=data.raw_content,
                category=extraction.category,
                description=extraction.description,
                priority=extraction.priority,
                sentiment=extraction.sentiment,
                status="Open"
            )

        session.add(new_ticket)
        session.commit()
        session.refresh(new_ticket)

        # Update logs with ticket ID
        log_ingest.ticket_id = new_ticket.id
        log_ai.ticket_id = new_ticket.id
        session.add(log_ingest)
        session.add(log_ai)
        session.commit()

        return new_ticket

    def get_all_tickets(self, session: Session):
        return session.exec(select(Ticket).order_by(Ticket.created_at.desc())).all()

    def get_logs(self, session: Session):
        return session.exec(select(LogEntry).order_by(LogEntry.timestamp.desc()).limit(50)).all()

ticket_service = TicketService()
