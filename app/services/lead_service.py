from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.business import Business
from app.models.lead import Lead
from app.schemas.lead import LeadCreate, LeadUpdate


def create_lead(
    db: Session,
    business: Business,
    lead_data: LeadCreate,
) -> Lead:
    lead = Lead(
        name=lead_data.name,
        email=lead_data.email,
        phone=lead_data.phone,
        interest=lead_data.interest,
        business_id=business.id,
    )

    db.add(lead)

    try:
        db.commit()
        db.refresh(lead)
    except Exception:
        db.rollback()
        raise

    return lead


def list_leads(
    db: Session,
    business: Business,
) -> list[Lead]:
    return (
        db.query(Lead)
        .filter(Lead.business_id == business.id)
        .order_by(Lead.created_at.desc())
        .all()
    )


def get_lead(
    db: Session,
    business: Business,
    lead_id: int,
) -> Lead:
    lead = (
        db.query(Lead)
        .filter(
            Lead.id == lead_id,
            Lead.business_id == business.id,
        )
        .first()
    )

    if lead is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lead not found",
        )

    return lead


def update_lead(
    db: Session,
    business: Business,
    lead_id: int,
    lead_data: LeadUpdate,
) -> Lead:
    lead = get_lead(
        db=db,
        business=business,
        lead_id=lead_id,
    )

    update_data = lead_data.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(lead, field, value)

    try:
        db.commit()
        db.refresh(lead)
    except Exception:
        db.rollback()
        raise

    return lead


def delete_lead(
    db: Session,
    business: Business,
    lead_id: int,
) -> None:
    lead = get_lead(
        db=db,
        business=business,
        lead_id=lead_id,
    )

    db.delete(lead)

    try:
        db.commit()
    except Exception:
        db.rollback()
        raise


def find_existing_lead(
    db: Session,
    business: Business,
    phone: str | None = None,
    email: str | None = None,
) -> Lead | None:
    query = db.query(Lead).filter(
        Lead.business_id == business.id
    )

    if phone:
        lead = query.filter(Lead.phone == phone).first()

        if lead:
            return lead

    if email:
        lead = query.filter(Lead.email == email).first()

        if lead:
            return lead

    return None


def create_or_update_lead(
    db: Session,
    business: Business,
    lead_data: LeadCreate,
) -> Lead:
    existing = find_existing_lead(
        db=db,
        business=business,
        phone=lead_data.phone,
        email=lead_data.email,
    )

    if existing:
        if lead_data.name:
            existing.name = lead_data.name

        if lead_data.email:
            existing.email = lead_data.email

        if lead_data.phone:
            existing.phone = lead_data.phone

        if lead_data.interest:
            existing.interest = lead_data.interest

        try:
            db.commit()
            db.refresh(existing)
        except Exception:
            db.rollback()
            raise

        return existing

    return create_lead(
        db=db,
        business=business,
        lead_data=lead_data,
    )