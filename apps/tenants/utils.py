import hashlib
import secrets
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from django.utils import timezone as dj_timezone

from apps.tenants.constants import (
    DEFAULT_COUNTRY,
    DEFAULT_CURRENCY,
    DEFAULT_TIMEZONE,
    DOMAIN_VERIFICATION_TOKEN_LENGTH,
    INVITATION_TOKEN_LENGTH,
    TENANT_SLUG_MAX_LENGTH,
)


_SLUG_TRANSLATION = {
    "à": "a", "á": "a", "â": "a", "ã": "a", "ä": "a", "å": "a",
    "ç": "c", "è": "e", "é": "e", "ê": "e", "ë": "e",
    "ì": "i", "í": "i", "î": "i", "ï": "i",
    "ñ": "n", "ò": "o", "ó": "o", "ô": "o", "õ": "o", "ö": "o",
    "ù": "u", "ú": "u", "û": "u", "ü": "u", "ý": "y", "ÿ": "y",
}


def slugify_tenant_name(name: str) -> str:
    if not name:
        return ""
    normalized = "".join(_SLUG_TRANSLATION.get(ch, ch) for ch in name.lower())
    cleaned = []
    last_hyphen = False
    for ch in normalized:
        if ch.isalnum():
            cleaned.append(ch)
            last_hyphen = False
        elif not last_hyphen:
            cleaned.append("-")
            last_hyphen = True
    slug = "".join(cleaned).strip("-")
    return slug[:TENANT_SLUG_MAX_LENGTH]


def generate_invitation_token() -> str:
    return secrets.token_urlsafe(INVITATION_TOKEN_LENGTH)


def hash_invitation_token(token: str) -> str:
    if not token:
        return ""
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def generate_domain_verification_token() -> str:
    return secrets.token_hex(DOMAIN_VERIFICATION_TOKEN_LENGTH // 2)


def invitation_expiry(issued_at: datetime, ttl_hours: int) -> datetime:
    return issued_at + timedelta(hours=ttl_hours)


def is_invitation_expired(issued_at: datetime, ttl_hours: int, *, now=None) -> bool:
    reference = now or dj_timezone.now()
    return issued_at + timedelta(hours=ttl_hours) <= reference


def default_tenant_locale() -> dict:
    return {
        "country": DEFAULT_COUNTRY,
        "currency": DEFAULT_CURRENCY,
        "timezone": DEFAULT_TIMEZONE,
    }


def localize_datetime(value: datetime, tenant_timezone: str):
    if value is None:
        return None
    try:
        tz = ZoneInfo(tenant_timezone or DEFAULT_TIMEZONE)
    except Exception:
        tz = ZoneInfo(DEFAULT_TIMEZONE)
    if value.tzinfo is None:
        value = value.replace(tzinfo=ZoneInfo("UTC"))
    return value.astimezone(tz)


def extract_subdomain(host: str, *, root_domain: str) -> str:
    if not host or not root_domain:
        return ""
    host = host.lower().strip()
    root = root_domain.lower().strip()
    if host == root or not host.endswith("." + root):
        return ""
    return host[: -(len(root) + 1)]


def normalize_host(host: str) -> str:
    if not host:
        return ""
    value = host.lower().strip()
    if ":" in value:
        value = value.split(":", 1)[0]
    return value.rstrip(".")