import re
from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.auth import get_current_user
from app.database import get_db
from app.models.user import User

from app.schemas.appointment import AppointmentCreate
from app.schemas.chat import ChatRequest, ChatResponse
from app.schemas.conversation import ConversationResponse
from app.schemas.lead import LeadCreate

from app.services.ai_service import generate_ai_reply
from app.services.appointment_intent_service import has_appointment_intent
from app.services.appointment_service import create_appointment
from app.services.business_service import get_my_business
from app.services.conversation_service import (
    get_conversation_history,
    save_conversation,
)
from app.services.document_service import search_documents
from app.services.knowledge_service import search_knowledge_items
from app.services.lead_service import create_or_update_lead
from app.services.product_service import search_products


router = APIRouter(
    prefix="/chat",
    tags=["AI Chat"],
)


def extract_name(message: str) -> str:
    message_lower = message.lower()

    markers = [
        "my name is ",
        "name is ",
        "намайг ",
        "миний нэр ",
    ]

    for marker in markers:
        if marker in message_lower:
            start = message_lower.find(marker) + len(marker)
            remaining = message[start:].strip()

            stop_words = [
                " and ",
                " phone ",
                " email ",
                " appointment ",
                " утас ",
                " имэйл ",
                " цаг ",
                ",",
            ]

            for stop in stop_words:
                if stop in remaining.lower():
                    index = remaining.lower().find(stop)
                    remaining = remaining[:index]

            name = remaining.strip()

            if len(name) >= 2:
                return name.title()

    return "Chat Customer"


def extract_phone(message: str) -> str | None:
    matches = re.findall(r"\d+", message)

    for match in matches:
        if len(match) >= 8:
            return match

    return None


def extract_email(message: str) -> str | None:
    match = re.search(
        r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
        message,
    )

    if match:
        return match.group(0)

    return None


def extract_appointment_time(
    message: str,
) -> datetime | None:
    message_lower = message.lower().strip()

    numeric_pattern = (
        r"(\d{4}-\d{2}-\d{2})"
        r"(?:\s+at|\s+)?\s*"
        r"(\d{1,2}:\d{2})"
    )

    match = re.search(numeric_pattern, message_lower)

    if match:
        date_part = match.group(1)
        time_part = match.group(2)

        try:
            return datetime.fromisoformat(
                f"{date_part}T{time_part}"
            )
        except ValueError:
            pass

    tomorrow_pattern = (
        r"tomorrow"
        r"(?:\s+at)?\s+"
        r"(\d{1,2})"
        r"(?::(\d{2}))?"
        r"\s*(am|pm)?"
    )

    match = re.search(tomorrow_pattern, message_lower)

    if match:
        hour = int(match.group(1))
        minute = int(match.group(2) or 0)
        period = match.group(3)

        if period == "pm" and hour != 12:
            hour += 12

        if period == "am" and hour == 12:
            hour = 0

        if hour > 23 or minute > 59:
            return None

        tomorrow = datetime.now() + timedelta(days=1)

        return tomorrow.replace(
            hour=hour,
            minute=minute,
            second=0,
            microsecond=0,
        )

    month_names = {
        "january": 1,
        "february": 2,
        "march": 3,
        "april": 4,
        "may": 5,
        "june": 6,
        "july": 7,
        "august": 8,
        "september": 9,
        "october": 10,
        "november": 11,
        "december": 12,
    }

    month_pattern = (
        r"(january|february|march|april|may|june|"
        r"july|august|september|october|november|december)"
        r"\s+(\d{1,2})"
        r"(?:\s+at)?\s+"
        r"(\d{1,2})"
        r"(?::(\d{2}))?"
        r"\s*(am|pm)?"
    )

    match = re.search(month_pattern, message_lower)

    if match:
        month_name = match.group(1)
        day = int(match.group(2))
        hour = int(match.group(3))
        minute = int(match.group(4) or 0)
        period = match.group(5)

        if period == "pm" and hour != 12:
            hour += 12

        if period == "am" and hour == 12:
            hour = 0

        if hour > 23 or minute > 59:
            return None

        now = datetime.now()
        month = month_names[month_name]
        year = now.year

        try:
            result = datetime(
                year,
                month,
                day,
                hour,
                minute,
            )

            if result < now:
                result = datetime(
                    year + 1,
                    month,
                    day,
                    hour,
                    minute,
                )

            return result

        except ValueError:
            return None

    return None


def extract_time_only(
    message: str,
) -> tuple[int, int] | None:
    pattern = (
        r"(\d{1,2})"
        r"(?::(\d{2}))?"
        r"\s*(am|pm)"
    )

    match = re.search(
        pattern,
        message.lower(),
    )

    if not match:
        return None

    hour = int(match.group(1))
    minute = int(match.group(2) or 0)
    period = match.group(3)

    if period == "pm" and hour != 12:
        hour += 12

    if period == "am" and hour == 12:
        hour = 0

    if hour > 23 or minute > 59:
        return None

    return hour, minute


def extract_suggested_slots(
    text: str,
) -> list[datetime]:
    slots = []

    matches = re.findall(
        r"(\d{4}-\d{2}-\d{2})\s+(\d{2}:\d{2})",
        text,
    )

    for date_part, time_part in matches:
        try:
            slots.append(
                datetime.fromisoformat(
                    f"{date_part}T{time_part}"
                )
            )
        except ValueError:
            continue

    return slots


def get_pending_selected_slot(
    history,
) -> datetime | None:
    if not history:
        return None

    recent_history = history[:5]

    for index, conversation in enumerate(recent_history):
        ai_reply = conversation.ai_reply or ""
        user_message = conversation.user_message or ""

        if (
            "please send your name and phone number"
            in ai_reply.lower()
        ):
            chosen_time = extract_time_only(
                user_message
            )

            if chosen_time is None:
                continue

            chosen_hour, chosen_minute = chosen_time

            for older in recent_history[index + 1:]:
                older_reply = older.ai_reply or ""

                suggested_slots = extract_suggested_slots(
                    older_reply
                )

                for slot in suggested_slots:
                    if (
                        slot.hour == chosen_hour
                        and slot.minute == chosen_minute
                    ):
                        return slot

    return None


def has_buying_intent(
    message: str,
) -> bool:
    message_lower = message.lower()

    buying_words = [
        "buy",
        "purchase",
        "interested",
        "order",
        "want this",
        "авах",
        "сонирхож",
        "захиалах",
        "худалдаж авах",
    ]

    return any(
        word in message_lower
        for word in buying_words
    )


@router.post(
    "",
    response_model=ChatResponse,
)
def chat_with_assistant(
    chat_data: ChatRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    business = get_my_business(
        db=db,
        current_user=current_user,
    )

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

    history = get_conversation_history(
        db=db,
        business=business,
         session_id=chat_data.session_id,
    )

    phone = extract_phone(chat_data.message)
    email = extract_email(chat_data.message)
    customer_name = extract_name(chat_data.message)

    appointment_time = extract_appointment_time(
        chat_data.message
    )

    pending_selected_slot = get_pending_selected_slot(
        history
    )

    selected_slot = None

    if history:
        latest = history[0]

        suggested_slots = extract_suggested_slots(
            latest.ai_reply or ""
        )

        chosen_time = extract_time_only(
            chat_data.message
        )

        if suggested_slots and chosen_time:
            chosen_hour, chosen_minute = chosen_time

            for slot in suggested_slots:
                if (
                    slot.hour == chosen_hour
                    and slot.minute == chosen_minute
                ):
                    selected_slot = slot
                    break

    previous_interest = None

    if history:
        latest = history[0]

        if has_buying_intent(
            latest.user_message or ""
        ):
            previous_interest = (
                latest.user_message
            )

    if (
        pending_selected_slot is not None
        and phone is not None
        and customer_name != "Chat Customer"
    ):
        appointment_data = AppointmentCreate(
            customer_name=customer_name,
            customer_phone=phone,
            customer_email=email,
            appointment_time=pending_selected_slot,
            notes=(
                "Appointment created from "
                "selected suggested slot"
            ),
        )

        try:
            create_appointment(
                db=db,
                business=business,
                appointment_data=appointment_data,
            )

            reply = (
                "Your appointment has been confirmed for "
                f"{pending_selected_slot.strftime('%Y-%m-%d %H:%M')}."
            )

        except HTTPException as exc:
            if exc.status_code == 409:
                if isinstance(exc.detail, dict):
                    slots = exc.detail.get(
                        "available_slots",
                        [],
                    )

                    if slots:
                        reply = (
                            "That time is no longer available. "
                            "Here are some other available times: "
                            + ", ".join(slots)
                            + "."
                        )
                    else:
                        reply = (
                            "That time is no longer available."
                        )
                else:
                    reply = (
                        "That time is no longer available."
                    )
            else:
                raise

    elif selected_slot is not None:
        reply = (
            "Great. I can book "
            f"{selected_slot.strftime('%Y-%m-%d %H:%M')}. "
            "Please send your name and phone number."
        )

    elif (
        appointment_time is not None
        and phone is not None
        and customer_name != "Chat Customer"
    ):
        appointment_data = AppointmentCreate(
            customer_name=customer_name,
            customer_phone=phone,
            customer_email=email,
            appointment_time=appointment_time,
            notes="Appointment created from chat",
        )

        try:
            create_appointment(
                db=db,
                business=business,
                appointment_data=appointment_data,
            )

            reply = (
                "Your appointment has been scheduled for "
                f"{appointment_time.strftime('%Y-%m-%d %H:%M')}."
            )

        except HTTPException as exc:
            if (
                exc.status_code == 409
                and isinstance(exc.detail, dict)
            ):
                slots = exc.detail.get(
                    "available_slots",
                    [],
                )

                if slots:
                    reply = (
                        "That time is already booked. "
                        "Here are some available times: "
                        + ", ".join(slots)
                        + "."
                    )
                else:
                    reply = (
                        "That appointment time is already booked."
                    )
            else:
                raise

    elif has_appointment_intent(
        chat_data.message
    ):
        reply = (
            "Sure! I can help you book an appointment. "
            "Please send your name, phone number, "
            "and preferred appointment date and time. "
            "For example: August 30 at 2:30 PM."
        )

    elif phone and previous_interest:
        lead_data = LeadCreate(
            name=customer_name,
            phone=phone,
            email=email,
            interest=previous_interest,
        )

        create_or_update_lead(
            db=db,
            business=business,
            lead_data=lead_data,
        )

        reply = (
            f"Thank you, {customer_name}! "
            "Your contact information has been saved. "
            "Our team will contact you soon."
        )

    elif has_buying_intent(
        chat_data.message
    ):
        reply = (
            "Great! Please send your name, "
            "phone number, and optionally "
            "your email address."
        )

    else:
        reply = generate_ai_reply(
            message=chat_data.message,
            business=business,
            documents=documents,
            knowledge_items=knowledge_items,
            products=products,
        )

    save_conversation(
        db=db,
        business=business,
        user_message=chat_data.message,
        ai_reply=reply,
          session_id=chat_data.session_id,
    )

    return ChatResponse(
        reply=reply,
    )


@router.get(
    "/history",
    response_model=list[ConversationResponse],
)
def read_chat_history(
    session_id: str = "admin",
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    business = get_my_business(
        db=db,
        current_user=current_user,
    )

    return get_conversation_history(
        db=db,
        business=business,
        session_id=session_id,
    )