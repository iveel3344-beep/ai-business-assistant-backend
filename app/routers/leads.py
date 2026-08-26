from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from app.core.auth import get_current_user
from app.database import get_db
from app.models.user import User
from app.schemas.lead import (
    LeadCreate,
    LeadResponse,
    LeadUpdate,
)
from app.services.business_service import get_my_business
from app.services.lead_service import (
    create_lead,
    delete_lead,
    get_lead,
    list_leads,
    update_lead,
)


router = APIRouter(
    prefix="/leads",
    tags=["Leads"],
)


@router.post(
    "",
    response_model=LeadResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_lead_endpoint(
    lead_data: LeadCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    business = get_my_business(db, current_user)

    return create_lead(
        db=db,
        business=business,
        lead_data=lead_data,
    )


@router.get(
    "",
    response_model=list[LeadResponse],
)
def list_leads_endpoint(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    business = get_my_business(db, current_user)

    return list_leads(
        db=db,
        business=business,
    )


@router.get(
    "/{lead_id}",
    response_model=LeadResponse,
)
def get_lead_endpoint(
    lead_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    business = get_my_business(db, current_user)

    return get_lead(
        db=db,
        business=business,
        lead_id=lead_id,
    )


@router.put(
    "/{lead_id}",
    response_model=LeadResponse,
)
def update_lead_endpoint(
    lead_id: int,
    lead_data: LeadUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    business = get_my_business(db, current_user)

    return update_lead(
        db=db,
        business=business,
        lead_id=lead_id,
        lead_data=lead_data,
    )


@router.delete(
    "/{lead_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_lead_endpoint(
    lead_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    business = get_my_business(db, current_user)

    delete_lead(
        db=db,
        business=business,
        lead_id=lead_id,
    )

    return Response(status_code=status.HTTP_204_NO_CONTENT)