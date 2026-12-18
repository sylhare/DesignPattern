"""Hexagonal architecture domain models and exceptions."""

from __future__ import annotations

import re
from dataclasses import dataclass


class InvalidUserDataError(ValueError):
    """Raised when user attributes violate domain rules."""


class UserAlreadyExistsError(Exception):
    """Raised when a user cannot be created because they already exist."""


class UserNotFoundError(Exception):
    """Raised when a user cannot be located in the repository."""


_EMAIL_REGEX = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")


@dataclass(frozen=True)
class User:
    """Core domain user entity."""

    id: str
    name: str
    email: str
    is_active: bool = True

    def __post_init__(self) -> None:
        if not self.id or not self.id.strip():
            raise InvalidUserDataError("User id cannot be empty.")
        if not self.name or not self.name.strip():
            raise InvalidUserDataError("User name cannot be empty.")
        if not self.email or not _EMAIL_REGEX.match(self.email):
            raise InvalidUserDataError(f"Invalid user email: '{self.email}'.")

    def deactivate(self) -> User:
        """Return a new User instance with deactivated status."""
        return User(
            id=self.id,
            name=self.name,
            email=self.email,
            is_active=False,
        )
