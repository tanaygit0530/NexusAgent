from pydantic import BaseModel, Field
from typing import List, Optional

class AIExtractionResult(BaseModel):
    category: str = Field(description="The category of the IT issue (e.g., Network, Hardware, Software, Access, General)")
    description: str = Field(description="A concise summary of the issue")
    priority: str = Field(description="High, Medium, or Low based on the urgency")
    sentiment: str = Field(description="Positive, Neutral, or Negative sentiment of the user")
    is_valid_it_request: bool = Field(description="Whether the input is actually an IT support request")

class TicketCreateSchema(BaseModel):
    source: str
    sender: str
    raw_content: str
    external_id: str

class TicketResponse(BaseModel):
    id: int
    source: str
    sender: str
    category: str
    description: str
    raw_content: str | None 
    priority: str
    sentiment: str
    status: str
    created_at: str
    
    class Config:
        from_attributes = True

class DashboardStats(BaseModel):
    total_tickets: int
    open_tickets: int
    resolved_tickets: int
    avg_sentiment: str
