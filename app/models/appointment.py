from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from app.database import Base


class Appointment(Base):
    __tablename__ = "appointments"

    id = Column(
        Integer,
        primary_key=True,
        index=True,
    )

    customer_name = Column(
        String(150),
        nullable=False,
    )

    customer_phone = Column(
        String(50),
        nullable=True,
    )

    customer_email = Column(
        String(255),
        nullable=True,
    )

    appointment_time = Column(
        DateTime(timezone=True),
        nullable=False,
    )

    notes = Column(
        Text,
        nullable=True,
    )

    status = Column(
        String(50),
        nullable=False,
        default="scheduled",
    )

    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    business_id = Column(
        Integer,
        ForeignKey("businesses.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    business = relationship(
        "Business",
        back_populates="appointments",
    )