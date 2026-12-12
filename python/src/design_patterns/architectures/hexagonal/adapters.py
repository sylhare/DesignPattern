"""Secondary adapters implementing external port contracts."""

from __future__ import annotations

from .domain import User
from .ports import (
    NotificationPort,
    UserRepository,
)


class InMemoryUserRepository(UserRepository):
    """In-memory storage adapter for User entities."""

    def __init__(self) -> None:
        self._users: dict[str, User] = {}

    def save(self, user: User) -> None:
        self._users[user.id] = user

    def get_by_id(self, user_id: str) -> User | None:
        return self._users.get(user_id)

    def get_by_email(self, email: str) -> User | None:
        normalized = email.strip().lower()
        for user in self._users.values():
            if user.email.lower() == normalized:
                return user
        return None

    def delete(self, user_id: str) -> bool:
        return self._users.pop(user_id, None) is not None

    def count(self) -> int:
        return len(self._users)


class InMemoryNotificationAdapter(NotificationPort):
    """In-memory recording adapter for outgoing notifications."""

    def __init__(self) -> None:
        self.sent_messages: list[tuple[str, str]] = []

    def send_notification(self, recipient: str, message: str) -> None:
        self.sent_messages.append((recipient, message))

    def clear(self) -> None:
        self.sent_messages.clear()
