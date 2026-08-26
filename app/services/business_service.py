from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.business import Business
from app.models.user import User
from app.schemas.business import BusinessCreate, BusinessUpdate


def create_business(
    db: Session,
    business_data: BusinessCreate,
    current_user: User,
) -> Business:
    existing_business = (
        db.query(Business)
        .filter(Business.owner_id == current_user.id)
        .first()
    )

    if existing_business:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You already have a business profile",
        )

    business = Business(
        business_name=business_data.business_name,
        industry=business_data.industry,
        description=business_data.description,
        preferred_language=business_data.preferred_language,
        owner_id=current_user.id,
    )

    db.add(business)

    try:
        db.commit()
        db.refresh(business)
    except Exception:
        db.rollback()
        raise

    return business


def get_my_business(
    db: Session,
    current_user: User,
) -> Business:
    business = (
        db.query(Business)
        .filter(Business.owner_id == current_user.id)
        .first()
    )

    if business is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Business profile not found",
        )

    return business


def update_my_business(
    db: Session,
    business_data: BusinessUpdate,
    current_user: User,
) -> Business:
    business = get_my_business(db, current_user)

    update_data = business_data.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(business, field, value)

    try:
        db.commit()
        db.refresh(business)
    except Exception:
        db.rollback()
        raise

    return business