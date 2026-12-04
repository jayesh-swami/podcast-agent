"""The email sender interface. Implementations are in senders/ (Gmail over SMTP, and a
fake that only logs, for load tests: Gmail caps how much one account sends a day)."""

from abc import ABC, abstractmethod


class EmailSender(ABC):
    @abstractmethod
    def send(self, to: str, subject: str, body: str) -> None: ...
