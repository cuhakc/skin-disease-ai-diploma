"""Small in-process sliding-window rate limiter for login and upload.

Single-instance only; a shared store (e.g. Redis) is needed when the API
runs with several replicas. Documented as a known limitation.
"""

import threading
import time
from collections import defaultdict, deque

from fastapi import Request

from .errors import ApiError


class RateLimiter:
    def __init__(self) -> None:
        self._hits: dict[str, deque[float]] = defaultdict(deque)
        self._lock = threading.Lock()

    def reset(self) -> None:
        with self._lock:
            self._hits.clear()

    def check(self, key: str, limit: int, window: int) -> None:
        now = time.monotonic()
        with self._lock:
            q = self._hits[key]
            while q and now - q[0] > window:
                q.popleft()
            if len(q) >= limit:
                retry = max(1, int(window - (now - q[0])))
                raise ApiError(429, "rate_limited", "Too many requests, try again later",
                               headers={"Retry-After": str(retry)})
            q.append(now)


def client_key(request: Request, scope: str) -> str:
    host = request.client.host if request.client else "unknown"
    return f"{scope}:{host}"
