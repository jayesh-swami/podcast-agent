"""Gmail over SMTP, signed in with an app password."""

import smtplib
from email.message import EmailMessage
from email.utils import formataddr

from podcast_agent.mailer.sender import EmailSender


class SmtpSender(EmailSender):
    def __init__(self, user: str, password: str, from_name: str) -> None:
        self._user = user
        self._password = password
        self._from_name = from_name

    def send(self, to: str, subject: str, body: str) -> None:
        message = EmailMessage()
        message["From"] = formataddr((self._from_name, self._user))
        message["To"] = to
        message["Subject"] = subject
        message.set_content(body)
        with smtplib.SMTP("smtp.gmail.com", 587, timeout=30) as smtp:
            smtp.starttls()
            smtp.login(self._user, self._password)
            smtp.send_message(message)
