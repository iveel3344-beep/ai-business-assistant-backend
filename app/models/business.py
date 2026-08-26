from sqlalchemy import Column, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from app.database import Base


class Business(Base):
    __tablename__ = "businesses"

    id = Column(Integer, primary_key=True, index=True)

    business_name = Column(String(150), nullable=False)

    industry = Column(String(100), nullable=False)

    description = Column(Text, nullable=True)

    preferred_language = Column(
        String(10),
        nullable=False,
        default="mn",
    )

    owner_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
    )

    owner = relationship(
        "User",
        back_populates="business",
    )

    conversations = relationship(
        "Conversation",
        back_populates="business",
        cascade="all, delete-orphan",
    )
    
    appointments = relationship(
    "Appointment",
    back_populates="business",
    cascade="all, delete-orphan",
    )
    
    knowledge_items = relationship(
        "KnowledgeItem",
        back_populates="business",
        cascade="all, delete-orphan",
    )
    
    documents = relationship(
    "Document",
    back_populates="business",
    cascade="all, delete-orphan",
    )
    
    products = relationship(
    "Product",
    back_populates="business",
    cascade="all, delete-orphan",
    )
    
    leads = relationship(
    "Lead",
    back_populates="business",
    cascade="all, delete-orphan",
    )