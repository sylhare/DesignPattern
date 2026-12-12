from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional


@dataclass
class HttpRequestContext:
    request_count: int = 0
    token: Optional[str] = None
    body: Optional[str] = None


class RequestHandler(ABC):
    @abstractmethod
    def set_next(self, handler: "RequestHandler") -> "RequestHandler":
        pass

    @abstractmethod
    def handle(self, request: HttpRequestContext) -> str:
        pass


class BaseRequestHandler(RequestHandler):
    def __init__(self) -> None:
        self._next_handler: Optional[RequestHandler] = None

    def set_next(self, handler: RequestHandler) -> RequestHandler:
        self._next_handler = handler
        return handler

    def handle(self, request: HttpRequestContext) -> str:
        if self._next_handler is not None:
            return self._next_handler.handle(request)
        return "OK: Request processed successfully"


class AuthenticationHandler(BaseRequestHandler):
    def handle(self, request: HttpRequestContext) -> str:
        if not request.token or request.token != "valid-token":
            return "FAIL: Unauthorized"
        return super().handle(request)


class RateLimitHandler(BaseRequestHandler):
    def __init__(self, max_requests: int = 10) -> None:
        super().__init__()
        self._max_requests = max_requests

    def handle(self, request: HttpRequestContext) -> str:
        if request.request_count > self._max_requests:
            return "FAIL: Rate limit exceeded"
        return super().handle(request)


class PayloadValidationHandler(BaseRequestHandler):
    def handle(self, request: HttpRequestContext) -> str:
        if not request.body or not request.body.strip():
            return "FAIL: Missing body"
        return super().handle(request)
