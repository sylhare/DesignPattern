"""Hexagonal architecture application service orchestrating domain logic."""

from __future__ import annotations

from .domain import (
    User,
    UserAlreadyExistsError,
    UserNotFoundError,
)
from .ports import (
    NotificationPort,
    UserRepository,
)


class UserService:
    """Application use-case service implementing primary port interactions."""

    def __init__(self, repository: UserRepository, notifier: NotificationPort) -> None:
        self._repository = repository
        self._notifier = notifier

    def register_user(self, user_id: str, name: str, email: str) -> User:
        """Register a new user, persist, and notify."""
        if self._repository.get_by_id(user_id) is not None:
            raise UserAlreadyExistsError(f"User with id '{user_id}' already exists.")

        if self._repository.get_by_email(email) is not None:
            raise UserAlreadyExistsError(f"User with email '{email}' already exists.")

        user = User(id=user_id, name=name, email=email)
        self._repository.save(user)
        self._notifier.send_notification(user.email, f"Welcome to the platform, {user.name}!")
        return user

    def deactivate_user(self, user_id: str) -> User:
        """Deactivate existing user and notify."""
        user = self._repository.get_by_id(user_id)
        if user is None:
            raise UserNotFoundError(f"User with id '{user_id}' not found.")

        deactivated = user.deactivate()
        self._repository.save(deactivated)
        self._notifier.send_notification(
            deactivated.email, "Your account has been deactivated."
        )
        return deactivated
