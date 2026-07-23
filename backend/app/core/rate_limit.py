from collections import defaultdict, deque
from threading import Lock
from time import monotonic

from fastapi import HTTPException, Request, status

from app.core.config import settings

_requests: dict[str, deque[float]] = defaultdict(deque)
_lock = Lock()


def _client_ip(request: Request) -> str:
    if settings.trust_proxy_headers:
        forwarded_for = request.headers.get("x-forwarded-for")
        if forwarded_for:
            return forwarded_for.split(",", 1)[0].strip()
    return request.client.host if request.client else "unknown"


def enforce_submission_rate(request: Request) -> None:
    now = monotonic()
    cutoff = now - settings.submission_rate_window_seconds
    key = _client_ip(request)

    with _lock:
        timestamps = _requests[key]
        while timestamps and timestamps[0] <= cutoff:
            timestamps.popleft()
        if len(timestamps) >= settings.submission_rate_limit:
            retry_after = max(1, int(timestamps[0] - cutoff))
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Too many submissions. Please wait and try again.",
                headers={"Retry-After": str(retry_after)},
            )
        timestamps.append(now)


def reset_rate_limits() -> None:
    with _lock:
        _requests.clear()
