from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from app.core.auth import get_current_user
from app.database import get_db
from app.models.user import User
from app.schemas.appointment import (
    AppointmentCreate,
    AppointmentResponse,
    AppointmentUpdate,
)
from app.services.appointment_service import (
    create_appointment,
    delete_appointment,
    get_appointment,
    list_appointments,
    update_appointment,
)
from app.services.business_service import get_my_business


router = APIRouter(
    prefix="/appointments",
    tags=["Appointments"],
)


@router.post(
    "",
    response_model=AppointmentResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_appointment_endpoint(
    appointment_data: AppointmentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    business = get_my_business(
        db=db,
        current_user=current_user,
    )

    return create_appointment(
        db=db,
        business=business,
        appointment_data=appointment_data,
    )


@router.get(
    "",
    response_model=list[AppointmentResponse],
)
def list_appointments_endpoint(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    business = get_my_business(
        db=db,
        current_user=current_user,
    )

    return list_appointments(
        db=db,
        business=business,
    )


@router.get(
    "/{appointment_id}",
    response_model=AppointmentResponse,
)
def get_appointment_endpoint(
    appointment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    business = get_my_business(
        db=db,
        current_user=current_user,
    )

    return get_appointment(
        db=db,
        business=business,
        appointment_id=appointment_id,
    )


@router.put(
    "/{appointment_id}",
    response_model=AppointmentResponse,
)
def update_appointment_endpoint(
    appointment_id: int,
    appointment_data: AppointmentUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    business = get_my_business(
        db=db,
        current_user=current_user,
    )

    return update_appointment(
        db=db,
        business=business,
        appointment_id=appointment_id,
        appointment_data=appointment_data,
    )


@router.delete(
    "/{appointment_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_appointment_endpoint(
    appointment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    business = get_my_business(
        db=db,
        current_user=current_user,
    )

    delete_appointment(
        db=db,
        business=business,
        appointment_id=appointment_id,
    )

    return Response(
        status_code=status.HTTP_204_NO_CONTENT
    )