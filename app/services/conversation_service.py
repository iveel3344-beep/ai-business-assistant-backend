from sqlalchemy.orm import Session

from app.models.business import Business
from app.models.conversation import Conversation


def save_conversation(
    db: Session,
    business: Business,
    user_message: str,
    ai_reply: str,
    session_id: str = "admin",
) -> Conversation:
    """
    Save one conversation message pair.

    session_id separates conversations belonging
    to different customers.

    The default "admin" session keeps the existing
    dashboard Chat page working.
    """

    conversation = Conversation(
        session_id=session_id,
        user_message=user_message,
        ai_reply=ai_reply,
        business_id=business.id,
    )

    db.add(conversation)

    try:
        db.commit()
        db.refresh(conversation)

    except Exception:
        db.rollback()
        raise

    return conversation


def get_conversation_history(
    db: Session,
    business: Business,
    session_id: str = "admin",
) -> list[Conversation]:
    """
    Return conversation history for one business
    and one specific chat session.
    """

    return (
        db.query(Conversation)
        .filter(
            Conversation.business_id == business.id,
            Conversation.session_id == session_id,
        )
        .order_by(
            Conversation.created_at.desc()
        )
        .all()
    )


def get_all_conversations(
    db: Session,
    business: Business,
) -> list[Conversation]:
    """
    Return every conversation for the business.

    This can later be used by the admin dashboard
    to see conversations from all customers.
    """

    return (
        db.query(Conversation)
        .filter(
            Conversation.business_id == business.id
        )
        .order_by(
            Conversation.created_at.desc()
        )
        .all()
    )