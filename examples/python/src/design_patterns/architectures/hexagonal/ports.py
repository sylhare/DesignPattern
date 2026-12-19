"""Hexagonal architecture boundary ports (inbound and outbound interfaces)."""

from __future__ import annotations

from abc import ABC, abstractmethod

from .domain import User


class UserRepository(ABC):
    """Outbound repository port for persisting User entities."""

    @abstractmethod
    def save(self, user: User) -> None:
        """Persist a user aggregate."""
        raise NotImplementedError

    @abstractmethod
    def get_by_id(self, user_id: str) -> User | None:
        """Fetch user by unique identifier."""
        raise NotImplementedError

    @abstractmethod
    def get_by_email(self, email: str) -> User | None:
        """Fetch user by unique email address."""
        raise NotImplementedError

    @abstractmethod
    def delete(self, user_id: str) -> bool:
        """Remove a user by identifier."""
        raise NotImplementedError


class NotificationPort(ABC):
    """Outbound port for messaging and user notifications."""

    @abstractmethod
    def send_notification(self, recipient: str, message: str) -> None:
        """Send notification to the recipient."""
        raise NotImplementedError
