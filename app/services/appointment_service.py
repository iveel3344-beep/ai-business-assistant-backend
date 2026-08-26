from datetime import timedelta

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.appointment import Appointment
from app.models.business import Business
from app.schemas.appointment import (
    AppointmentCreate,
    AppointmentUpdate,
)


def appointment_time_exists(
    db: Session,
    business: Business,
    appointment_time,
    exclude_appointment_id: int | None = None,
) -> bool:
    query = db.query(Appointment).filter(
        Appointment.business_id == business.id,
        Appointment.appointment_time == appointment_time,
        Appointment.status != "cancelled",
    )

    # Useful when updating an existing appointment:
    # don't treat the appointment itself as a conflict.
    if exclude_appointment_id is not None:
        query = query.filter(
            Appointment.id != exclude_appointment_id
        )

    existing = query.first()

    return existing is not None


def get_available_slots(
    db: Session,
    business: Business,
    requested_time,
    count: int = 3,
):
    available_slots = []

    # Start checking 30 minutes after requested time.
    candidate_time = requested_time + timedelta(minutes=30)

    # Safety limit prevents an endless loop.
    attempts = 0
    max_attempts = 48

    while (
        len(available_slots) < count
        and attempts < max_attempts
    ):
        exists = appointment_time_exists(
            db=db,
            business=business,
            appointment_time=candidate_time,
        )

        if not exists:
            available_slots.append(candidate_time)

        candidate_time += timedelta(minutes=30)
        attempts += 1

    return available_slots


def create_appointment(
    db: Session,
    business: Business,
    appointment_data: AppointmentCreate,
) -> Appointment:
    # Check whether requested time is already occupied.
    if appointment_time_exists(
        db=db,
        business=business,
        appointment_time=appointment_data.appointment_time,
    ):
        available_slots = get_available_slots(
            db=db,
            business=business,
            requested_time=appointment_data.appointment_time,
        )

        formatted_slots = [
            slot.strftime("%Y-%m-%d %H:%M")
            for slot in available_slots
        ]

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail={
                "message": "This appointment time is already booked",
                "available_slots": formatted_slots,
            },
        )

    appointment = Appointment(
        customer_name=appointment_data.customer_name,
        customer_phone=appointment_data.customer_phone,
        customer_email=appointment_data.customer_email,
        appointment_time=appointment_data.appointment_time,
        notes=appointment_data.notes,
        business_id=business.id,
    )

    db.add(appointment)

    try:
        db.commit()
        db.refresh(appointment)

    except Exception:
        db.rollback()
        raise

    return appointment


def list_appointments(
    db: Session,
    business: Business,
) -> list[Appointment]:
    return (
        db.query(Appointment)
        .filter(
            Appointment.business_id == business.id
        )
        .order_by(
            Appointment.appointment_time.asc()
        )
        .all()
    )


def get_appointment(
    db: Session,
    business: Business,
    appointment_id: int,
) -> Appointment:
    appointment = (
        db.query(Appointment)
        .filter(
            Appointment.id == appointment_id,
            Appointment.business_id == business.id,
        )
        .first()
    )

    if appointment is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Appointment not found",
        )

    return appointment


def update_appointment(
    db: Session,
    business: Business,
    appointment_id: int,
    appointment_data: AppointmentUpdate,
) -> Appointment:
    appointment = get_appointment(
        db=db,
        business=business,
        appointment_id=appointment_id,
    )

    update_data = appointment_data.model_dump(
        exclude_unset=True
    )

    # If appointment time is being changed,
    # check the new time for conflicts.
    new_time = update_data.get("appointment_time")

    if new_time is not None:
        conflict = appointment_time_exists(
            db=db,
            business=business,
            appointment_time=new_time,
            exclude_appointment_id=appointment.id,
        )

        if conflict:
            available_slots = get_available_slots(
                db=db,
                business=business,
                requested_time=new_time,
            )

            formatted_slots = [
                slot.strftime("%Y-%m-%d %H:%M")
                for slot in available_slots
            ]

            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail={
                    "message": (
                        "This appointment time is already booked"
                    ),
                    "available_slots": formatted_slots,
                },
            )

    for field, value in update_data.items():
        setattr(
            appointment,
            field,
            value,
        )

    try:
        db.commit()
        db.refresh(appointment)

    except Exception:
        db.rollback()
        raise

    return appointment


def delete_appointment(
    db: Session,
    business: Business,
    appointment_id: int,
) -> None:
    appointment = get_appointment(
        db=db,
        business=business,
        appointment_id=appointment_id,
    )

    db.delete(appointment)

    try:
        db.commit()

    except Exception:
        db.rollback()
        raise