from datetime import datetime

from pydantic import BaseModel


class ConversationResponse(BaseModel):
    id: int
    session_id: str
    user_message: str
    ai_reply: str
    created_at: datetime
    business_id: int

    class Config:
        from_attributes = True