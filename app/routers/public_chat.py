from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.business import Business

from app.schemas.public_chat import (
    PublicChatRequest,
    PublicChatResponse,
)

from app.schemas.public_business import (
    PublicBusinessResponse,
)

from app.services.ai_service import generate_ai_reply
from app.services.conversation_service import (
    get_conversation_history,
    save_conversation,
)
from app.services.document_service import search_documents
from app.services.knowledge_service import search_knowledge_items
from app.services.product_service import search_products


router = APIRouter(
    prefix="/public",
    tags=["Public Chat"],
)


# =========================================================
# PUBLIC BUSINESS INFO
# =========================================================

@router.get(
    "/business/{business_id}",
    response_model=PublicBusinessResponse,
)
def get_public_business(
    business_id: int,
    db: Session = Depends(get_db),
):
    business = (
        db.query(Business)
        .filter(Business.id == business_id)
        .first()
    )

    if business is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Business not found",
        )

    return business


# =========================================================
# PUBLIC CHAT
# =========================================================

@router.post(
    "/chat",
    response_model=PublicChatResponse,
)
def public_chat(
    chat_data: PublicChatRequest,
    db: Session = Depends(get_db),
):
    # ---------------------------------------------------------
    # FIND BUSINESS
    # ---------------------------------------------------------

    business = (
        db.query(Business)
        .filter(
            Business.id == chat_data.business_id
        )
        .first()
    )

    if business is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Business not found",
        )

    # ---------------------------------------------------------
    # SEARCH BUSINESS DATA
    # ---------------------------------------------------------

    documents = search_documents(
        db=db,
        business=business,
        query=chat_data.message,
    )

    knowledge_items = search_knowledge_items(
        db=db,
        business=business,
        query=chat_data.message,
    )

    products = search_products(
        db=db,
        business=business,
        query=chat_data.message,
    )

    # ---------------------------------------------------------
    # CUSTOMER CONVERSATION HISTORY
    # ---------------------------------------------------------

    history = get_conversation_history(
        db=db,
        business=business,
        session_id=chat_data.session_id,
    )

    # Keep this variable for the next step where
    # conversation history will be passed to the AI.
    _ = history

    # ---------------------------------------------------------
    # GENERATE RESPONSE
    # ---------------------------------------------------------

    reply = generate_ai_reply(
        message=chat_data.message,
        business=business,
        documents=documents,
        knowledge_items=knowledge_items,
        products=products,
    )

    # ---------------------------------------------------------
    # SAVE CONVERSATION
    # ---------------------------------------------------------

    save_conversation(
        db=db,
        business=business,
        user_message=chat_data.message,
        ai_reply=reply,
        session_id=chat_data.session_id,
    )

    return PublicChatResponse(
        reply=reply,
    )