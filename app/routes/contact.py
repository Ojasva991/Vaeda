import smtplib
from email.message import EmailMessage

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field

from app.config import settings

router = APIRouter(prefix="/contact", tags=["Contact"])


class ContactRequest(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    email: str = Field(min_length=3, max_length=254)
    subject: str = Field(min_length=1, max_length=150)
    message: str = Field(min_length=10, max_length=3000)


@router.post("", status_code=status.HTTP_202_ACCEPTED)
def submit_contact(payload: ContactRequest) -> dict:
    required = (
        settings.SMTP_HOST,
        settings.SMTP_PORT,
        settings.SMTP_USER,
        settings.SMTP_PASSWORD,
        settings.CONTACT_TO_EMAIL,
        settings.CONTACT_FROM_EMAIL,
    )
    if not all(required):
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Contact email delivery is not configured.",
        )
    if "@" not in payload.email or " " in payload.email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Enter a valid email address.",
        )

    email = EmailMessage()
    email["Subject"] = f"[Vaeda Contact] {payload.subject}"
    email["From"] = settings.CONTACT_FROM_EMAIL
    email["To"] = settings.CONTACT_TO_EMAIL
    email["Reply-To"] = payload.email
    email.set_content(
        f"Name: {payload.name}\n"
        f"Email: {payload.email}\n\n"
        f"{payload.message}",
    )

    try:
        with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=15) as smtp:
            smtp.starttls()
            smtp.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
            smtp.send_message(email)
    except (smtplib.SMTPException, TimeoutError, OSError) as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="The contact message could not be delivered.",
        ) from exc

    return {"message": "Your message has been sent."}
