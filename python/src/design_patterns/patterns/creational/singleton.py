import threading
from typing import Any, Optional, Self


class AppConfig:
    _instance: Optional["AppConfig"] = None
    _lock: threading.Lock = threading.Lock()
    _settings: dict[str, Any]

    def __new__(cls) -> Self:
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    instance = super().__new__(cls)
                    instance._settings = {}
                    cls._instance = instance
        return cls._instance  # type: ignore[return-value]

    @classmethod
    def get_instance(cls) -> "AppConfig":
        return cls()

    @classmethod
    def reset_instance(cls) -> None:
        with cls._lock:
            cls._instance = None

    def get(self, key: str, default: Any | None = None) -> Any | None:
        return self._settings.get(key, default)

    def set(self, key: str, value: Any) -> None:
        self._settings[key] = value

    def has(self, key: str) -> bool:
        return key in self._settings

    def clear(self) -> None:
        self._settings.clear()
