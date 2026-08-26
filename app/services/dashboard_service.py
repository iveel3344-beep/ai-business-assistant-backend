from sqlalchemy.orm import Session

from app.models.appointment import Appointment
from app.models.business import Business
from app.models.conversation import Conversation
from app.models.document import Document
from app.models.knowledge import KnowledgeItem
from app.models.lead import Lead
from app.models.product import Product


def get_dashboard_stats(
    db: Session,
    business: Business,
) -> dict:
    products = (
        db.query(Product)
        .filter(Product.business_id == business.id)
        .count()
    )

    leads = (
        db.query(Lead)
        .filter(Lead.business_id == business.id)
        .count()
    )

    appointments = (
        db.query(Appointment)
        .filter(Appointment.business_id == business.id)
        .count()
    )

    conversations = (
        db.query(Conversation)
        .filter(Conversation.business_id == business.id)
        .count()
    )

    documents = (
        db.query(Document)
        .filter(Document.business_id == business.id)
        .count()
    )

    knowledge_items = (
        db.query(KnowledgeItem)
        .filter(KnowledgeItem.business_id == business.id)
        .count()
    )

    return {
        "products": products,
        "leads": leads,
        "appointments": appointments,
        "conversations": conversations,
        "documents": documents,
        "knowledge_items": knowledge_items,
    }