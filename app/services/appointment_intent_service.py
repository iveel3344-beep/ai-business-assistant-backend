def has_appointment_intent(message: str) -> bool:
    message_lower = message.lower()

    appointment_words = [
        "appointment",
        "book appointment",
        "book a time",
        "schedule",
        "reservation",
        "booking",
        "цаг авах",
        "цаг захиалах",
        "цаг товлох",
        "захиалга",
    ]

    return any(
        word in message_lower
        for word in appointment_words
    )