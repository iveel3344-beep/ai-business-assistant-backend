from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.business import Business
from app.models.knowledge import KnowledgeItem
from app.schemas.knowledge import (
    KnowledgeCreate,
    KnowledgeUpdate,
)


def create_knowledge_item(
    db: Session,
    business: Business,
    knowledge_data: KnowledgeCreate,
) -> KnowledgeItem:
    item = KnowledgeItem(
        title=knowledge_data.title,
        content=knowledge_data.content,
        category=knowledge_data.category,
        business_id=business.id,
    )

    db.add(item)

    try:
        db.commit()
        db.refresh(item)
    except Exception:
        db.rollback()
        raise

    return item


def list_knowledge_items(
    db: Session,
    business: Business,
) -> list[KnowledgeItem]:
    return (
        db.query(KnowledgeItem)
        .filter(KnowledgeItem.business_id == business.id)
        .order_by(KnowledgeItem.created_at.desc())
        .all()
    )


def get_knowledge_item(
    db: Session,
    business: Business,
    item_id: int,
) -> KnowledgeItem:
    item = (
        db.query(KnowledgeItem)
        .filter(
            KnowledgeItem.id == item_id,
            KnowledgeItem.business_id == business.id,
        )
        .first()
    )

    if item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Knowledge item not found",
        )

    return item


def update_knowledge_item(
    db: Session,
    business: Business,
    item_id: int,
    knowledge_data: KnowledgeUpdate,
) -> KnowledgeItem:
    item = get_knowledge_item(
        db=db,
        business=business,
        item_id=item_id,
    )

    update_data = knowledge_data.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(item, field, value)

    try:
        db.commit()
        db.refresh(item)
    except Exception:
        db.rollback()
        raise

    return item


def delete_knowledge_item(
    db: Session,
    business: Business,
    item_id: int,
) -> None:
    item = get_knowledge_item(
        db=db,
        business=business,
        item_id=item_id,
    )

    db.delete(item)

    try:
        db.commit()
    except Exception:
        db.rollback()
        raise
def search_knowledge_items(
    db: Session,
    business: Business,
    query: str,
    limit: int = 5,
) -> list[KnowledgeItem]:
    query_words = [
        word.lower()
        for word in query.split()
        if len(word) >= 3
    ]

    items = (
        db.query(KnowledgeItem)
        .filter(KnowledgeItem.business_id == business.id)
        .all()
    )

    scored_items = []

    for item in items:
        searchable_text = f"{item.title} {item.content}".lower()

        score = sum(
            1
            for word in query_words
            if word in searchable_text
        )

        if score > 0:
            scored_items.append((score, item))

    scored_items.sort(
        key=lambda item: item[0],
        reverse=True,
    )

    return [
        item
        for _, item in scored_items[:limit]
    ]