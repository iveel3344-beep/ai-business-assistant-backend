from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.auth import get_current_user
from app.database import get_db
from app.models.user import User
from app.schemas.business import (
    BusinessCreate,
    BusinessResponse,
    BusinessUpdate,
)
from app.services.business_service import (
    create_business,
    get_my_business,
    update_my_business,
)


router = APIRouter(
    prefix="/business",
    tags=["Business"],
)


@router.post(
    "",
    response_model=BusinessResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_business_profile(
    business_data: BusinessCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return create_business(
        db=db,
        business_data=business_data,
        current_user=current_user,
    )


@router.get(
    "/me",
    response_model=BusinessResponse,
)
def read_my_business(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_my_business(
        db=db,
        current_user=current_user,
    )


@router.put(
    "/me",
    response_model=BusinessResponse,
)
def update_business_profile(
    business_data: BusinessUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return update_my_business(
        db=db,
        business_data=business_data,
        current_user=current_user,
    )