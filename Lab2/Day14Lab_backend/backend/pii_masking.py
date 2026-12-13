
import re


def mask_pii(text: str) -> str:
    """Mask email addresses and phone numbers."""

    # Mask email addresses
    text = re.sub(
        r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",
        "[EMAIL_MASKED]",
        text
    )

    # Mask phone numbers (10-digit and international formats)
    text = re.sub(
        r"(?<!\w)(?:\+?\d[\d\s().-]{7,}\d)(?!\w)",
        "[PHONE_MASKED]",
        text
    )

    return text
