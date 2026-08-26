from datetime import datetime

from pydantic import BaseModel


class DocumentResponse(BaseModel):
    id: int
    filename: str
    file_type: str
    extracted_text: str | None = None
    created_at: datetime
    business_id: int

    class Config:
        from_attributes = True