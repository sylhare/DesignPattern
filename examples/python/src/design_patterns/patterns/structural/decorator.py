import base64
from abc import ABC, abstractmethod


class MessageSender(ABC):
    @abstractmethod
    def send(self, message: str) -> str:
        pass


class BaseMessageSender(MessageSender):
    def send(self, message: str) -> str:
        return message


class MessageSenderDecorator(MessageSender, ABC):
    def __init__(self, wrappee: MessageSender) -> None:
        self._wrappee = wrappee


class TimestampDecorator(MessageSenderDecorator):
    def send(self, message: str) -> str:
        timestamp = "2026-01-01T00:00:00Z"
        return f"[{timestamp}] {self._wrappee.send(message)}"


class EncryptionDecorator(MessageSenderDecorator):
    def send(self, message: str) -> str:
        raw = self._wrappee.send(message)
        encoded = base64.b64encode(raw.encode("utf-8")).decode("utf-8")
        return f"ENCRYPTED:{encoded}"
