from datetime import datetime

from pydantic import BaseModel, EmailStr, Field


class LeadCreate(BaseModel):
    name: str = Field(min_length=2, max_length=150)
    email: EmailStr | None = None
    phone: str | None = Field(default=None, max_length=50)
    interest: str | None = None


class LeadUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=150)
    email: EmailStr | None = None
    phone: str | None = Field(default=None, max_length=50)
    interest: str | None = None
    status: str | None = Field(default=None, max_length=50)


class LeadResponse(BaseModel):
    id: int
    name: str
    email: EmailStr | None
    phone: str | None
    interest: str | None
    status: str
    created_at: datetime
    business_id: int

    class Config:
        from_attributes = True