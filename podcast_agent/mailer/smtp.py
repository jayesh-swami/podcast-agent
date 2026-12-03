import logging
import smtplib
from email.message import EmailMessage
from email.utils import formataddr

from podcast_agent.mailer.settings import settings

logger = logging.getLogger("mailer")


def send(to: str, subject: str, body: str) -> None:
    message = EmailMessage()
    message["From"] = formataddr((settings.email_from_name, settings.smtp_user))
    message["To"] = to
    message["Subject"] = subject
    message.set_content(body)
    if settings.providers == "fake":
        logger.info("fake send to %s: %s", to, subject)
        return
    with smtplib.SMTP("smtp.gmail.com", 587, timeout=30) as smtp:
        smtp.starttls()
        smtp.login(settings.smtp_user, settings.smtp_password)
        smtp.send_message(message)
