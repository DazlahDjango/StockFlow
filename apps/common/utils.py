import uuid
from datetime import datetime, timezone as dt_timezone


def generate_reference(prefix: str) -> str:
    return f"{prefix}-{uuid.uuid4().hex[:12].upper()}"


def utcnow() -> datetime:
    return datetime.now(tz=dt_timezone.utc)


def is_blank(value) -> bool:
    return value is None or (isinstance(value, str) and not value.strip())


def chunked(iterable, size: int):
    if size <= 0:
        raise ValueError("size must be greater than zero")
    bucket = []
    for item in iterable:
        bucket.append(item)
        if len(bucket) == size:
            yield bucket
            bucket = []
    if bucket:
        yield bucket


def coalesce(*values):
    for value in values:
        if value is not None:
            return value
    return None


def safe_int(value, default: int = 0) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        return default