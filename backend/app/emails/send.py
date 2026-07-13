import logging
from pathlib import Path

from fastapi_mail import FastMail, MessageSchema, ConnectionConfig, MessageType

from core.config import settings

logger = logging.getLogger(__name__)

_TEMPLATES_DIR = Path(__file__).parent / "templates"
_FRONTEND_URL = settings.run.frontend_url

_conf = ConnectionConfig(
    MAIL_USERNAME=settings.smtp.user,
    MAIL_PASSWORD=settings.smtp.password,
    MAIL_FROM=settings.smtp.sender_email,
    MAIL_PORT=settings.smtp.port,
    MAIL_SERVER=settings.smtp.host,
    MAIL_FROM_NAME=settings.smtp.from_email_name,
    MAIL_STARTTLS=True,
    MAIL_SSL_TLS=False,
    USE_CREDENTIALS=True,
    TEMPLATE_FOLDER=_TEMPLATES_DIR,
)

_fastmail = FastMail(_conf)


async def send_verification_email(email: str, first_name: str, token: str) -> None:
    verification_url = f"{_FRONTEND_URL}/verify-email?token={token}"
    message = MessageSchema(
        subject="Підтвердіть пошту",
        recipients=[email],
        template_body={
            "first_name": first_name,
            "verification_url": verification_url,
            "site_url": _FRONTEND_URL,
            "expire_hours": settings.auth_jwt.verification_token_expire_hours,
        },
        subtype=MessageType.html,
    )
    try:
        await _fastmail.send_message(message, template_name="verify_email.html")
    except Exception as e:
        logger.error("Failed to send verification email to %s: %s", email, e)


async def send_request_accepted_email(
    email: str,
    first_name: str,
    category_transmission_name: str,
    group_name: str,
) -> None:
    message = MessageSchema(
        subject="Заявку на навчання прийнято!",
        recipients=[email],
        template_body={
            "first_name": first_name,
            "category_transmission_name": category_transmission_name,
            "group_name": group_name,
            "site_url": _FRONTEND_URL,
        },
        subtype=MessageType.html,
    )
    try:
        await _fastmail.send_message(message, template_name="request_accepted.html")
    except Exception as e:
        logger.error("Failed to send request accepted email to %s: %s", email, e)


async def send_request_rejected_email(
    email: str,
    first_name: str,
    category_transmission_name: str,
) -> None:
    message = MessageSchema(
        subject="Заявку на навчання відхилено!",
        recipients=[email],
        template_body={
            "first_name": first_name,
            "category_transmission_name": category_transmission_name,
            "site_url": _FRONTEND_URL,
        },
        subtype=MessageType.html,
    )
    try:
        await _fastmail.send_message(message, template_name="request_rejected.html")
    except Exception as e:
        logger.error("Failed to send request rejected email to %s: %s", email, e)
