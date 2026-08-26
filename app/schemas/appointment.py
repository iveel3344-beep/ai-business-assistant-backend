from datetime import datetime

from pydantic import BaseModel, EmailStr, Field


class AppointmentCreate(BaseModel):
    customer_name: str = Field(min_length=2, max_length=150)
    customer_phone: str | None = Field(default=None, max_length=50)
    customer_email: EmailStr | None = None
    appointment_time: datetime
    notes: str | None = None


class AppointmentUpdate(BaseModel):
    customer_name: str | None = Field(
        default=None,
        min_length=2,
        max_length=150,
    )
    customer_phone: str | None = Field(
        default=None,
        max_length=50,
    )
    customer_email: EmailStr | None = None
    appointment_time: datetime | None = None
    notes: str | None = None
    status: str | None = Field(
        default=None,
        max_length=50,
    )


class AppointmentResponse(BaseModel):
    id: int
    customer_name: str
    customer_phone: str | None
    customer_email: EmailStr | None
    appointment_time: datetime
    notes: str | None
    status: str
    created_at: datetime
    business_id: int

    class Config:
        from_attributes = True