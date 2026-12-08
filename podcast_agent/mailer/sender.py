"""The email sender interface. Implementations are in senders/ (Gmail over SMTP, and a
fake that only logs, for load tests: Gmail caps how much one account sends a day)."""

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(frozen=True)
class Email:
    to: str
    subject: str
    text: str  # for mail programs that don't show HTML
    html: str


class EmailSender(ABC):
    @abstractmethod
    def send(self, email: Email) -> None: ...
