from datetime import datetime
from typing import Optional, List
from sqlmodel import SQLModel, Field, Relationship

class Ticket(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    external_id: str = Field(index=True)  # WhatsApp message SID or Email Message ID
    source: str  # "WhatsApp" or "Email"
    sender: str  # Phone number or Email address
    raw_content: str
    
    # Extracted fields
    category: str = Field(default="Uncategorized")
    description: str = Field(default="")
    priority: str = Field(default="Medium")
    sentiment: str = Field(default="Neutral")
    status: str = Field(default="Open")
    
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class LogEntry(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    ticket_id: Optional[int] = Field(default=None, foreign_key="ticket.id")
    event_type: str  # "Ingestion", "AI_Extraction", "Validation", "Notification"
    status: str  # "Success", "Failed", "Retrying"
    message: str
    details: str = Field(default="")
    timestamp: datetime = Field(default_factory=datetime.utcnow)
