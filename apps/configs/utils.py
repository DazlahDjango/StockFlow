from __future__ import annotations

import hashlib
import hmac
import json
import logging
import os
import re
import secrets
import uuid
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from decimal import Decimal
from pathlib import PurePosixPath
from typing import Any, Iterable, Mapping

from django.core.exceptions import ValidationError
from django.utils import timezone

from apps.configs.constants import AuditSeverity, ConfigDefaults, HealthStatus, JobPriority, JobStatus

logger = logging.getLogger("stockflow.configs")


def generate_uuid() -> str:
    return str(uuid.uuid4())


def generate_correlation_id() -> str:
    return uuid.uuid4().hex


def generate_token(length: int = 32) -> str:
    return secrets.token_urlsafe(length)


def generate_hex_token(length: int = 32) -> str:
    return secrets.token_hex(length)


def generate_key_check_value() -> str:
    return secrets.token_hex(ConfigDefaults.KEY_CHECK_VALUE_LENGTH // 2)


def now() -> datetime:
    return timezone.now()


def today() -> date:
    return timezone.localdate()


def parse_iso_datetime(value: str) -> datetime:
    if not isinstance(value, str) or not value.strip():
        raise ValidationError("Invalid ISO datetime.", code="invalid_datetime")
    text = value.strip().replace("Z", "+00:00")
    try:
        parsed = datetime.fromisoformat(text)
    except ValueError as exc:
        raise ValidationError(f"Invalid ISO datetime: {exc}.", code="invalid_datetime") from exc
    if timezone.is_naive(parsed):
        parsed = timezone.make_aware(parsed, timezone.get_current_timezone())
    return parsed


def format_iso_datetime(value: datetime | None) -> str:
    if value is None:
        return ""
    if timezone.is_naive(value):
        value = timezone.make_aware(value, timezone.get_current_timezone())
    return value.astimezone(timezone.utc).strftime(ConfigDefaults.ISO_TIMESTAMP_FORMAT)


def format_iso_date(value: date | None) -> str:
    if value is None:
        return ""
    return value.strftime(ConfigDefaults.ISO_DATE_FORMAT)


def safe_json_dumps(value: Any, *, sort_keys: bool = True, default: Any = str) -> str:
    return json.dumps(value, sort_keys=sort_keys, separators=(",", ":"), default=default)


def safe_json_loads(value: str, *, default: Any = None) -> Any:
    if not isinstance(value, str) or not value.strip():
        return default
    try:
        return json.loads(value)
    except (TypeError, ValueError):
        return default


def compute_checksum(data: bytes, algorithm: str = ConfigDefaults.CHECKSUM_ALGORITHM) -> str:
    if not isinstance(data, (bytes, bytearray)):
        raise TypeError("data must be bytes.")
    hasher = _resolve_hasher(algorithm)
    hasher.update(data)
    return hasher.hexdigest()


def compute_checksum_stream(stream: Any, algorithm: str = ConfigDefaults.CHECKSUM_ALGORITHM, chunk_size: int = ConfigDefaults.CHECKSUM_CHUNK_BYTES) -> str:
    hasher = _resolve_hasher(algorithm)
    while True:
        chunk = stream.read(chunk_size)
        if not chunk:
            break
        hasher.update(chunk)
    return hasher.hexdigest()


def compute_file_checksum(path: str, algorithm: str = ConfigDefaults.CHECKSUM_ALGORITHM, chunk_size: int = ConfigDefaults.CHECKSUM_CHUNK_BYTES) -> str:
    with open(path, "rb") as handle:
        return compute_checksum_stream(handle, algorithm=algorithm, chunk_size=chunk_size)


def constant_time_compare(left: str, right: str) -> bool:
    if not isinstance(left, str) or not isinstance(right, str):
        return False
    return hmac.compare_digest(left.encode("utf-8"), right.encode("utf-8"))


def _resolve_hasher(algorithm: str) -> Any:
    normalized = (algorithm or "").lower()
    if normalized == "sha256":
        return hashlib.sha256()
    if normalized == "sha512":
        return hashlib.sha512()
    if normalized == "blake2b":
        return hashlib.blake2b()
    if normalized == "blake2s":
        return hashlib.blake2s()
    if normalized == "md5":
        return hashlib.md5()
    raise ValueError(f"Unsupported checksum algorithm: {algorithm}.")


def mask_secret(value: str, *, visible_prefix: int = ConfigDefaults.MASK_VISIBLE_PREFIX, visible_suffix: int = ConfigDefaults.MASK_VISIBLE_SUFFIX) -> str:
    if value is None:
        return ""
    if not isinstance(value, str) or len(value) <= visible_prefix + visible_suffix:
        return ConfigDefaults.MASK_CHAR * max(1, len(str(value or "")))
    prefix = value[:visible_prefix]
    suffix = value[-visible_suffix:] if visible_suffix else ""
    masked = ConfigDefaults.MASK_CHAR * (len(value) - visible_prefix - visible_suffix)
    return f"{prefix}{masked}{suffix}"


def redact_value(value: Any) -> str:
    return ConfigDefaults.REDACTED_VALUE


def redact_mapping(payload: Any, *, paths: Iterable[str] | None = None, max_depth: int = ConfigDefaults.AUDIT_PARAMETER_MAX_DEPTH) -> Any:
    redaction_paths = tuple(paths) if paths is not None else ConfigDefaults.REDACTED_PATHS
    return _redact_recursive(payload, redaction_paths, 0, max_depth)


def _redact_recursive(value: Any, paths: tuple[str, ...], depth: int, max_depth: int) -> Any:
    if depth > max_depth:
        return ConfigDefaults.REDACTED_VALUE
    if isinstance(value, Mapping):
        result: dict[str, Any] = {}
        for key, item in value.items():
            key_str = str(key)
            if any(path in key_str.lower() for path in paths):
                result[key_str] = ConfigDefaults.REDACTED_VALUE
            else:
                result[key_str] = _redact_recursive(item, paths, depth + 1, max_depth)
        return result
    if isinstance(value, (list, tuple, set)):
        return [_redact_recursive(item, paths, depth + 1, max_depth) for item in value]
    if isinstance(value, (bytes, bytearray)):
        return f"<bytes:{len(value)}>"
    if isinstance(value, (datetime, date, time)):
        return value.isoformat()
    if isinstance(value, Decimal):
        return str(value)
    if isinstance(value, (str, int, float, bool)) or value is None:
        return value
    return str(value)


def scrub_text(text: str, secrets_to_mask: Iterable[str]) -> str:
    if not isinstance(text, str) or not text:
        return text
    result = text
    for secret in secrets_to_mask:
        if secret and isinstance(secret, str) and len(secret) >= ConfigDefaults.MASK_MIN_SECRET_LENGTH:
            result = result.replace(secret, ConfigDefaults.REDACTED_VALUE)
    return result


def sanitize_error_message(message: Any, *, max_length: int = ConfigDefaults.JOB_ERROR_MAX_LENGTH) -> str:
    text = str(message or "")
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", text)
    if len(text) > max_length:
        return text[: max_length - 3] + "..."
    return text


def truncate_text(value: str, max_length: int) -> str:
    if value is None:
        return ""
    text = str(value)
    if len(text) <= max_length:
        return text
    if max_length <= 3:
        return text[:max_length]
    return text[: max_length - 3] + "..."


def normalize_path(path: str) -> str:
    if not isinstance(path, str):
        raise ValidationError("Path must be a string.", code="invalid_path")
    normalized = str(PurePosixPath(path))
    if ".." in normalized.split("/"):
        raise ValidationError("Path traversal is not allowed.", code="path_traversal")
    return normalized


def join_storage_path(*parts: str) -> str:
    cleaned = [part.strip("/") for part in parts if part and part.strip("/")]
    if not cleaned:
        return ""
    return "/".join(cleaned)


def build_backup_object_key(*, tenant_id: str | None, backup_type: str, backup_id: str, filename: str) -> str:
    segments = ["backups"]
    if tenant_id:
        segments.extend(["tenants", tenant_id])
    segments.extend([backup_type, backup_id, filename])
    return join_storage_path(*segments)


def build_wal_object_key(*, timeline: int, segment: str) -> str:
    return join_storage_path("wal", f"t{timeline:08d}", segment)


def build_tape_manifest_key(*, backup_id: str) -> str:
    return join_storage_path(ConfigDefaults.TAPE_MANIFEST_PREFIX, f"{backup_id}.json")


def human_bytes(num_bytes: int) -> str:
    if not isinstance(num_bytes, (int, float)) or num_bytes < 0:
        return "0 B"
    size = float(num_bytes)
    for unit in ConfigDefaults.BYTE_UNITS:
        if size < 1024 or unit == ConfigDefaults.BYTE_UNITS[-1]:
            return f"{size:.2f} {unit}" if unit != "B" else f"{int(size)} B"
        size /= 1024
    return f"{size:.2f} PB"


def score_risk(likelihood: int, impact: int) -> int:
    return int(likelihood) * int(impact)


def classify_risk_severity(score: int) -> str:
    if score >= ConfigDefaults.RISK_CRITICAL_THRESHOLD:
        return "critical"
    if score >= ConfigDefaults.RISK_HIGH_THRESHOLD:
        return "high"
    if score >= ConfigDefaults.RISK_MEDIUM_THRESHOLD:
        return "medium"
    return "low"


def severity_from_health(statuses: Iterable[str]) -> str:
    values = list(statuses)
    if not values:
        return HealthStatus.UNKNOWN.value
    if any(status == HealthStatus.UNHEALTHY.value for status in values):
        return HealthStatus.UNHEALTHY.value
    if any(status == HealthStatus.DEGRADED.value for status in values):
        return HealthStatus.DEGRADED.value
    if all(status == HealthStatus.HEALTHY.value for status in values):
        return HealthStatus.HEALTHY.value
    return HealthStatus.UNKNOWN.value


def aggregate_health_ratio(healthy_count: int, total_count: int) -> str:
    if total_count <= 0:
        return HealthStatus.UNKNOWN.value
    ratio = healthy_count / total_count
    if ratio >= 1.0:
        return HealthStatus.HEALTHY.value
    if ratio >= ConfigDefaults.HEALTH_DEGRADED_THRESHOLD_RATIO:
        return HealthStatus.DEGRADED.value
    return HealthStatus.UNHEALTHY.value


def compute_backoff_seconds(attempt: int, *, base: int = ConfigDefaults.JOB_RETRY_BACKOFF_SECONDS, multiplier: float = ConfigDefaults.JOB_RETRY_BACKOFF_MULTIPLIER, max_seconds: int = ConfigDefaults.JOB_MAX_RETRY_BACKOFF_SECONDS) -> int:
    if attempt < 1:
        attempt = 1
    delay = int(base * (multiplier ** (attempt - 1)))
    return min(delay, max_seconds)


def should_retry_job(attempt: int, max_retries: int = ConfigDefaults.JOB_MAX_RETRIES) -> bool:
    return attempt < max_retries


def is_retryable_status(status: str) -> bool:
    return status in (JobStatus.RETRYING.value,)


def priority_weight(priority: str) -> int:
    order = {JobPriority.LOW.value: 1, JobPriority.NORMAL.value: 2, JobPriority.HIGH.value: 3, JobPriority.CRITICAL.value: 4}
    return order.get(priority, 2)


def audit_severity_for_action(action: str) -> str:
    critical_actions = ("key_compromised", "key_destroyed", "recovery_rolled_back", "audit_chain_broken", "tenant_restore_failed", "db_operation_blocked")
    if action in critical_actions:
        return AuditSeverity.CRITICAL.value
    if action.startswith("backup_") or action.startswith("recovery_") or action.startswith("key_") or action.startswith("dr_drill_"):
        return AuditSeverity.NOTICE.value
    if action.endswith("_failed") or action.endswith("_denied"):
        return AuditSeverity.WARNING.value
    return AuditSeverity.INFO.value


def utc_now_iso() -> str:
    return format_iso_datetime(now())


def parse_duration_to_seconds(value: str) -> int:
    from apps.configs.validators import parse_duration_seconds

    return parse_duration_seconds(value)


def parse_size_to_bytes(value: str) -> int:
    from apps.configs.validators import parse_byte_size

    return parse_byte_size(value)


def compute_retention_cutoff(*, unit: str, amount: int) -> datetime:
    mapping = {"hour": timedelta(hours=amount), "day": timedelta(days=amount), "week": timedelta(weeks=amount), "month": timedelta(days=amount * 30), "year": timedelta(days=amount * 365)}
    delta = mapping.get(unit)
    if delta is None:
        raise ValidationError("Unsupported retention unit.", code="invalid_retention_unit")
    return now() - delta


def build_audit_hash(previous_hash: str, payload: Mapping[str, Any]) -> str:
    base = previous_hash or ConfigDefaults.AUDIT_GENESIS_HASH
    serialized = safe_json_dumps(payload, sort_keys=True)
    hasher = hashlib.sha256()
    hasher.update(base.encode("utf-8"))
    hasher.update(serialized.encode("utf-8"))
    return hasher.hexdigest()


def verify_audit_hash(previous_hash: str, payload: Mapping[str, Any], expected_hash: str) -> bool:
    return constant_time_compare(build_audit_hash(previous_hash, payload), expected_hash)


def env_flag(name: str, default: bool = False) -> bool:
    raw = os.environ.get(name)
    if raw is None:
        return default
    return raw.strip().lower() in ("1", "true", "yes", "on")


def env_int(name: str, default: int) -> int:
    raw = os.environ.get(name)
    if raw is None:
        return default
    try:
        return int(raw)
    except (TypeError, ValueError):
        return default


def env_str(name: str, default: str = "") -> str:
    raw = os.environ.get(name)
    if raw is None:
        return default
    return raw


def is_local_master_key_configured() -> bool:
    if os.environ.get(ConfigDefaults.LOCAL_MASTER_KEY_ENV):
        return True
    return bool(os.environ.get(ConfigDefaults.LOCAL_MASTER_KEY_FILE_ENV))


def read_local_master_key_from_env() -> str:
    value = os.environ.get(ConfigDefaults.LOCAL_MASTER_KEY_ENV, "")
    if len(value) < ConfigDefaults.LOCAL_MASTER_KEY_MIN_LENGTH:
        raise ValidationError("Local master key env is missing or too short.", code="missing_master_key")
    return value


def read_local_master_key_from_file() -> str:
    path = os.environ.get(ConfigDefaults.LOCAL_MASTER_KEY_FILE_ENV, "")
    if not path or not os.path.isfile(path):
        raise ValidationError("Local master key file is missing.", code="missing_master_key")
    if os.stat(path).st_mode & 0o077:
        raise ValidationError("Local master key file permissions are too broad.", code="insecure_master_key_file")
    with open(path, "r", encoding="utf-8") as handle:
        value = handle.read().strip()
    if len(value) < ConfigDefaults.LOCAL_MASTER_KEY_MIN_LENGTH:
        raise ValidationError("Local master key is too short.", code="master_key_too_short")
    return value


@dataclass(frozen=True)
class TimeWindow:
    start: datetime
    end: datetime

    def contains(self, moment: datetime) -> bool:
        return self.start <= moment <= self.end


def build_time_window(*, duration_minutes: int, start_at: datetime | None = None) -> TimeWindow:
    start = start_at or now()
    return TimeWindow(start=start, end=start + timedelta(minutes=duration_minutes))


def chunked(iterable: Iterable[Any], size: int) -> Iterable[list[Any]]:
    if size < 1:
        raise ValueError("chunk size must be positive.")
    bucket: list[Any] = []
    for item in iterable:
        bucket.append(item)
        if len(bucket) >= size:
            yield bucket
            bucket = []
    if bucket:
        yield bucket


def unique_preserve_order(values: Iterable[Any]) -> list[Any]:
    seen: set[Any] = set()
    result: list[Any] = []
    for value in values:
        if value not in seen:
            seen.add(value)
            result.append(value)
    return result