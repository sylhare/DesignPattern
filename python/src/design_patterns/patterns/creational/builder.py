from dataclasses import dataclass, field
from typing import Optional


@dataclass(frozen=True)
class HttpRequest:
    url: str
    method: str
    headers: dict[str, str] = field(default_factory=dict)
    body: Optional[str] = None
    timeout: float = 5.0


class HttpRequestBuilder:
    def __init__(self) -> None:
        self._url: Optional[str] = None
        self._method: str = "GET"
        self._headers: dict[str, str] = {}
        self._body: Optional[str] = None
        self._timeout: float = 5.0

    def set_url(self, url: str) -> "HttpRequestBuilder":
        self._url = url
        return self

    def set_method(self, method: str) -> "HttpRequestBuilder":
        self._method = method.upper()
        return self

    def add_header(self, key: str, value: str) -> "HttpRequestBuilder":
        self._headers[key] = value
        return self

    def set_body(self, body: str) -> "HttpRequestBuilder":
        self._body = body
        return self

    def set_timeout(self, timeout: float) -> "HttpRequestBuilder":
        self._timeout = timeout
        return self

    def build(self) -> HttpRequest:
        if not self._url or not self._url.strip():
            raise ValueError("URL is required to build HttpRequest")
        return HttpRequest(
            url=self._url,
            method=self._method,
            headers=dict(self._headers),
            body=self._body,
            timeout=self._timeout,
        )
