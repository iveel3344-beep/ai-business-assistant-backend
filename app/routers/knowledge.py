from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from app.core.auth import get_current_user
from app.database import get_db
from app.models.user import User
from app.schemas.knowledge import (
    KnowledgeCreate,
    KnowledgeResponse,
    KnowledgeUpdate,
)
from app.services.business_service import get_my_business
from app.services.knowledge_service import (
    create_knowledge_item,
    delete_knowledge_item,
    get_knowledge_item,
    list_knowledge_items,
    update_knowledge_item,
)

router = APIRouter(
    prefix="/knowledge",
    tags=["Knowledge Base"],
)


@router.post(
    "",
    response_model=KnowledgeResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_item(
    knowledge_data: KnowledgeCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    business = get_my_business(db, current_user)

    return create_knowledge_item(
        db=db,
        business=business,
        knowledge_data=knowledge_data,
    )


@router.get(
    "",
    response_model=list[KnowledgeResponse],
)
def list_items(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    business = get_my_business(db, current_user)

    return list_knowledge_items(
        db=db,
        business=business,
    )


@router.get(
    "/{item_id}",
    response_model=KnowledgeResponse,
)
def read_item(
    item_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    business = get_my_business(db, current_user)

    return get_knowledge_item(
        db=db,
        business=business,
        item_id=item_id,
    )


@router.put(
    "/{item_id}",
    response_model=KnowledgeResponse,
)
def update_item(
    item_id: int,
    knowledge_data: KnowledgeUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    business = get_my_business(db, current_user)

    return update_knowledge_item(
        db=db,
        business=business,
        item_id=item_id,
        knowledge_data=knowledge_data,
    )


@router.delete(
    "/{item_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_item(
    item_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    business = get_my_business(db, current_user)

    delete_knowledge_item(
        db=db,
        business=business,
        item_id=item_id,
    )

    return Response(status_code=status.HTTP_204_NO_CONTENT)