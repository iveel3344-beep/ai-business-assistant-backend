from datetime import datetime

from pydantic import BaseModel, Field


class KnowledgeCreate(BaseModel):
    title: str = Field(min_length=2, max_length=200)
    content: str = Field(min_length=2)
    category: str | None = Field(default=None, max_length=100)


class KnowledgeUpdate(BaseModel):
    title: str | None = Field(
        default=None,
        min_length=2,
        max_length=200,
    )
    content: str | None = Field(
        default=None,
        min_length=2,
    )
    category: str | None = Field(
        default=None,
        max_length=100,
    )


class KnowledgeResponse(BaseModel):
    id: int
    title: str
    content: str
    category: str | None
    created_at: datetime
    business_id: int

    class Config:
        from_attributes = True