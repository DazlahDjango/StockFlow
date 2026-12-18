from __future__ import annotations

import re
from datetime import timedelta
from typing import Any, Iterable
from urllib.parse import urlparse

from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
from django.utils import timezone

from apps.configs.constants import CompressionAlgorithm, ConfigDefaults, KeyAlgorithm, KeyProviderType, RetentionStrategy, RetentionUnit, SettingType, StorageBackendType


def _compile(pattern: str) -> re.Pattern[str]:
    return re.compile(pattern)


def _fail(message: str, code: str = "invalid") -> None:
    raise ValidationError(message, code=code)


def validate_non_empty(value: Any, field: str = "value") -> None:
    if value is None:
        _fail(f"{field} cannot be null.", "required")
    if isinstance(value, str) and not value.strip():
        _fail(f"{field} cannot be blank.", "blank")
    if isinstance(value, (list, tuple, set, dict)) and len(value) == 0:
        _fail(f"{field} cannot be empty.", "empty")


def validate_max_length(value: str, max_length: int, field: str = "value") -> None:
    if value is not None and len(value) > max_length:
        _fail(f"{field} exceeds maximum length of {max_length}.", "max_length")


def validate_min_length(value: str, min_length: int, field: str = "value") -> None:
    if value is not None and len(value) < min_length:
        _fail(f"{field} must be at least {min_length} characters.", "min_length")


def validate_module_label(value: str) -> None:
    validate_non_empty(value, "module_label")
    validate_max_length(value, ConfigDefaults.MODULE_LABEL_MAX_LENGTH, "module_label")
    if not _compile(ConfigDefaults.MODULE_LABEL_PATTERN).match(value):
        _fail("module_label must match ^[a-z][a-z0-9_]*$.", "invalid_label")


def validate_dotted_path(value: str, field: str = "dotted_path") -> None:
    validate_non_empty(value, field)
    if ":" in value:
        module_path, attr = value.split(":", 1)
        if not module_path or not attr:
            _fail(f"{field} must be 'module.path:attribute'.", "invalid_path")
        validate_dotted_path(module_path, field)
        return
    parts = value.split(".")
    if len(parts) < 2 or any(not part or not part.isidentifier() for part in parts):
        _fail(f"{field} must be a dotted Python path.", "invalid_path")


def validate_version(value: str) -> None:
    validate_non_empty(value, "version")
    if not _compile(ConfigDefaults.VERSION_PATTERN).match(value):
        _fail("version must follow semantic versioning.", "invalid_version")


def validate_tenant_slug(value: str) -> None:
    validate_non_empty(value, "tenant_slug")
    validate_max_length(value, ConfigDefaults.TENANT_SLUG_MAX_LENGTH, "tenant_slug")
    if not _compile(ConfigDefaults.TENANT_SLUG_PATTERN).match(value):
        _fail("tenant_slug contains invalid characters.", "invalid_slug")


def validate_setting_key(value: str) -> None:
    validate_non_empty(value, "setting_key")
    validate_max_length(value, ConfigDefaults.SETTING_KEY_MAX_LENGTH, "setting_key")
    if not _compile(ConfigDefaults.SETTING_KEY_PATTERN).match(value):
        _fail("setting_key must be lowercase dotted segments.", "invalid_key")


def validate_feature_flag_key(value: str) -> None:
    validate_non_empty(value, "feature_flag_key")
    validate_max_length(value, ConfigDefaults.FEATURE_FLAG_KEY_MAX_LENGTH, "feature_flag_key")
    if not _compile(ConfigDefaults.FEATURE_FLAG_KEY_PATTERN).match(value):
        _fail("feature_flag_key must be lowercase dotted segments.", "invalid_key")


def validate_storage_backend_name(value: str) -> None:
    validate_non_empty(value, "storage_backend_name")
    validate_max_length(value, ConfigDefaults.STORAGE_BACKEND_NAME_MAX_LENGTH, "storage_backend_name")
    if not _compile(ConfigDefaults.STORAGE_BACKEND_NAME_PATTERN).match(value):
        _fail("storage_backend_name contains invalid characters.", "invalid_name")


def validate_storage_backend_type(value: str) -> None:
    if value not in StorageBackendType.values():
        _fail(f"Unsupported storage backend type: {value}.", "invalid_storage_type")


def validate_key_provider_type(value: str) -> None:
    if value not in KeyProviderType.values():
        _fail(f"Unsupported key provider type: {value}.", "invalid_provider_type")


def validate_key_algorithm(value: str) -> None:
    if value not in KeyAlgorithm.values():
        _fail(f"Unsupported key algorithm: {value}.", "invalid_algorithm")


def validate_compression(value: str) -> None:
    if value not in CompressionAlgorithm.values():
        _fail(f"Unsupported compression algorithm: {value}.", "invalid_compression")


def validate_retention_strategy(value: str) -> None:
    if value not in RetentionStrategy.values():
        _fail(f"Unsupported retention strategy: {value}.", "invalid_retention_strategy")


def validate_retention_unit(value: str) -> None:
    if value not in RetentionUnit.values():
        _fail(f"Unsupported retention unit: {value}.", "invalid_retention_unit")


def validate_cron_expression(value: str) -> None:
    validate_non_empty(value, "cron")
    parts = value.split()
    if len(parts) != ConfigDefaults.CRON_FIELD_COUNT:
        _fail("cron expression must have exactly 5 fields.", "invalid_cron")
    ranges = ((ConfigDefaults.CRON_MINUTE_MIN, ConfigDefaults.CRON_MINUTE_MAX), (ConfigDefaults.CRON_HOUR_MIN, ConfigDefaults.CRON_HOUR_MAX), (ConfigDefaults.CRON_DOM_MIN, ConfigDefaults.CRON_DOM_MAX), (ConfigDefaults.CRON_MONTH_MIN, ConfigDefaults.CRON_MONTH_MAX), (ConfigDefaults.CRON_DOW_MIN, ConfigDefaults.CRON_DOW_MAX))
    for part, (low, high) in zip(parts, ranges):
        for token in part.split(","):
            if "/" in token:
                base, step = token.split("/", 1)
                if not step.isdigit() or int(step) <= 0:
                    _fail("cron step must be a positive integer.", "invalid_cron")
                token = base
            if token == "*":
                continue
            if "-" in token:
                start, end = token.split("-", 1)
                if not start.isdigit() or not end.isdigit():
                    _fail("cron range must be numeric.", "invalid_cron")
                if not (low <= int(start) <= int(end) <= high):
                    _fail("cron range out of bounds.", "invalid_cron")
                continue
            if not token.isdigit() or not (low <= int(token) <= high):
                _fail("cron value out of bounds.", "invalid_cron")


def validate_interval_seconds(value: int, field: str = "interval_seconds") -> None:
    if not isinstance(value, int) or isinstance(value, bool):
        _fail(f"{field} must be an integer.", "invalid_type")
    if value < 1 or value > 2592000:
        _fail(f"{field} must be between 1 and 2592000 seconds.", "invalid_interval")


def validate_duration_string(value: str, field: str = "duration") -> None:
    validate_non_empty(value, field)
    match = _compile(r"^(\d+)(s|m|h|d|w)$").match(value.strip())
    if not match:
        _fail(f"{field} must be a duration like '30s', '15m', '24h', '7d', '4w'.", "invalid_duration")
    amount = int(match.group(1))
    if amount <= 0:
        _fail(f"{field} must be positive.", "invalid_duration")


def parse_duration_seconds(value: str) -> int:
    validate_duration_string(value)
    match = _compile(r"^(\d+)(s|m|h|d|w)$").match(value.strip())
    amount = int(match.group(1))
    unit = match.group(2)
    factors = {"s": 1, "m": 60, "h": 3600, "d": 86400, "w": 604800}
    return amount * factors[unit]


def parse_duration_to_timedelta(value: str) -> timedelta:
    return timedelta(seconds=parse_duration_seconds(value))


def validate_byte_size(value: int, field: str = "byte_size") -> None:
    if not isinstance(value, int) or isinstance(value, bool):
        _fail(f"{field} must be an integer.", "invalid_type")
    if value < 0:
        _fail(f"{field} cannot be negative.", "invalid_size")


def validate_byte_size_string(value: str, field: str = "byte_size") -> None:
    validate_non_empty(value, field)
    match = _compile(r"^(\d+(?:\.\d+)?)\s*(B|KB|MB|GB|TB|PB)$", re.IGNORECASE).match(value.strip())
    if not match:
        _fail(f"{field} must be a size like '10GB'.", "invalid_size")


def parse_byte_size(value: str) -> int:
    validate_byte_size_string(value)
    match = _compile(r"^(\d+(?:\.\d+)?)\s*(B|KB|MB|GB|TB|PB)$", re.IGNORECASE).match(value.strip())
    number = float(match.group(1))
    unit = match.group(2).upper()
    return int(number * ConfigDefaults.BYTE_UNIT_FACTORS[unit])


def validate_checksum_algorithm(value: str) -> None:
    if value not in ("sha256", "sha512", "blake2b", "blake2s", "md5"):
        _fail(f"Unsupported checksum algorithm: {value}.", "invalid_checksum_algorithm")


def validate_hex_checksum(value: str, field: str = "checksum") -> None:
    validate_non_empty(value, field)
    if not _compile(r"^[a-fA-F0-9]+$").match(value):
        _fail(f"{field} must be hexadecimal.", "invalid_checksum")


def validate_local_path(value: str) -> None:
    validate_non_empty(value, "local_path")
    validate_max_length(value, ConfigDefaults.STORAGE_PATH_MAX_LENGTH, "local_path")
    if not value.startswith(ConfigDefaults.LOCAL_PATH_PREFIX):
        _fail("local_path must be absolute.", "invalid_path")
    if ".." in value.split("/"):
        _fail("local_path cannot contain traversal segments.", "path_traversal")
    if "\x00" in value:
        _fail("local_path contains null byte.", "invalid_path")


def validate_nfs_path(value: str) -> None:
    validate_non_empty(value, "nfs_path")
    validate_max_length(value, ConfigDefaults.STORAGE_PATH_MAX_LENGTH, "nfs_path")
    if not value.startswith(ConfigDefaults.NFS_PATH_PREFIX):
        _fail("nfs_path must be absolute.", "invalid_path")
    if ".." in value.split("/"):
        _fail("nfs_path cannot contain traversal segments.", "path_traversal")


def validate_s3_bucket(value: str) -> None:
    validate_non_empty(value, "s3_bucket")
    if not _compile(ConfigDefaults.S3_BUCKET_PATTERN).match(value):
        _fail("s3_bucket name is invalid.", "invalid_bucket")


def validate_gcs_bucket(value: str) -> None:
    validate_non_empty(value, "gcs_bucket")
    if not _compile(ConfigDefaults.GCS_BUCKET_PATTERN).match(value):
        _fail("gcs_bucket name is invalid.", "invalid_bucket")


def validate_azure_container(value: str) -> None:
    validate_non_empty(value, "azure_container")
    if not _compile(ConfigDefaults.AZURE_CONTAINER_PATTERN).match(value):
        _fail("azure_container name is invalid.", "invalid_container")


def validate_storage_uri(value: str, backend_type: str) -> None:
    validate_non_empty(value, "storage_uri")
    validate_max_length(value, ConfigDefaults.STORAGE_PATH_MAX_LENGTH, "storage_uri")
    if backend_type == StorageBackendType.LOCAL.value:
        validate_local_path(value)
        return
    if backend_type == StorageBackendType.NFS.value:
        validate_nfs_path(value)
        return
    parsed = urlparse(value)
    if not parsed.scheme:
        _fail("storage_uri must include a scheme.", "invalid_uri")
    if backend_type == StorageBackendType.S3.value and parsed.scheme not in ("s3", "s3a"):
        _fail("S3 storage_uri must use s3:// scheme.", "invalid_uri")
    if backend_type == StorageBackendType.GCS.value and parsed.scheme not in ("gs", "gcs"):
        _fail("GCS storage_uri must use gs:// scheme.", "invalid_uri")
    if backend_type == StorageBackendType.AZURE.value and parsed.scheme not in ("az", "azure", "abfs", "abfss"):
        _fail("Azure storage_uri must use az:// scheme.", "invalid_uri")
    if backend_type == StorageBackendType.TAPE.value:
        validate_tape_label(value)


def validate_tape_label(value: str) -> None:
    validate_non_empty(value, "tape_label")
    validate_max_length(value, ConfigDefaults.TAPE_LABEL_MAX_LENGTH, "tape_label")
    if not _compile(ConfigDefaults.TAPE_LABEL_PATTERN).match(value):
        _fail("tape_label contains invalid characters.", "invalid_tape_label")


def validate_storage_key(value: str) -> None:
    validate_non_empty(value, "storage_key")
    validate_max_length(value, ConfigDefaults.STORAGE_KEY_MAX_LENGTH, "storage_key")
    if value.startswith("/") or ".." in value.split("/"):
        _fail("storage_key must be relative and traversal-free.", "invalid_storage_key")


def validate_encryption_key_material(value: bytes, field: str = "key_material") -> None:
    if not isinstance(value, (bytes, bytearray)):
        _fail(f"{field} must be bytes.", "invalid_type")
    if len(value) < ConfigDefaults.KEY_MIN_MATERIAL_BYTES:
        _fail(f"{field} must be at least {ConfigDefaults.KEY_MIN_MATERIAL_BYTES} bytes.", "key_too_short")


def validate_key_check_value(value: str) -> None:
    validate_non_empty(value, "key_check_value")
    if len(value) != ConfigDefaults.KEY_CHECK_VALUE_LENGTH:
        _fail("key_check_value has invalid length.", "invalid_check_value")
    if not _compile(r"^[a-fA-F0-9]+$").match(value):
        _fail("key_check_value must be hexadecimal.", "invalid_check_value")


def validate_secret_value(value: str) -> None:
    validate_non_empty(value, "secret")
    if len(value) < ConfigDefaults.MASK_MIN_SECRET_LENGTH:
        _fail(f"secret must be at least {ConfigDefaults.MASK_MIN_SECRET_LENGTH} characters.", "secret_too_short")


def validate_redaction_paths(paths: Iterable[str]) -> None:
    for path in paths:
        if not isinstance(path, str) or not path.strip():
            _fail("Redaction paths must be non-empty strings.", "invalid_redaction_path")
        if any(char in path for char in (".", "[", "]")):
            _fail("Redaction paths cannot contain structural characters.", "invalid_redaction_path")


def validate_dict_depth(value: Any, max_depth: int, current_depth: int = 0) -> None:
    if current_depth > max_depth:
        _fail("Nested structure exceeds maximum depth.", "max_depth")
    if isinstance(value, dict):
        for nested in value.values():
            validate_dict_depth(nested, max_depth, current_depth + 1)
    elif isinstance(value, (list, tuple)):
        for nested in value:
            validate_dict_depth(nested, max_depth, current_depth + 1)


def validate_json_serializable(value: Any) -> None:
    import json

    try:
        json.dumps(value, default=str)
    except (TypeError, ValueError) as exc:
        _fail(f"Value is not JSON serializable: {exc}.", "invalid_json")


def validate_json_size(value: Any, max_bytes: int = ConfigDefaults.AUDIT_PARAMETER_MAX_BYTES) -> None:
    import json

    serialized = json.dumps(value, default=str)
    if len(serialized.encode("utf-8")) > max_bytes:
        _fail(f"JSON payload exceeds {max_bytes} bytes.", "json_too_large")


def validate_setting_value(value: Any, setting_type: str, enum_values: Iterable[str] | None = None) -> None:
    if setting_type == SettingType.STRING.value:
        if not isinstance(value, str):
            _fail("Setting value must be a string.", "invalid_type")
        validate_max_length(value, ConfigDefaults.SETTINGS_MAX_VALUE_BYTES, "value")
        return
    if setting_type == SettingType.INTEGER.value:
        if not isinstance(value, int) or isinstance(value, bool):
            _fail("Setting value must be an integer.", "invalid_type")
        return
    if setting_type == SettingType.FLOAT.value:
        if not isinstance(value, (int, float)) or isinstance(value, bool):
            _fail("Setting value must be numeric.", "invalid_type")
        return
    if setting_type == SettingType.BOOLEAN.value:
        if not isinstance(value, bool):
            _fail("Setting value must be a boolean.", "invalid_type")
        return
    if setting_type == SettingType.JSON.value:
        validate_json_serializable(value)
        validate_json_size(value, ConfigDefaults.SETTINGS_MAX_VALUE_BYTES)
        return
    if setting_type == SettingType.LIST.value:
        if not isinstance(value, list):
            _fail("Setting value must be a list.", "invalid_type")
        validate_json_serializable(value)
        return
    if setting_type == SettingType.ENUM.value:
        if not isinstance(value, str):
            _fail("Enum setting value must be a string.", "invalid_type")
        if enum_values is None or value not in set(enum_values):
            _fail("Enum setting value is not permitted.", "invalid_enum_value")
        return
    if setting_type == SettingType.DURATION.value:
        validate_duration_string(value)
        return
    if setting_type == SettingType.CRON.value:
        validate_cron_expression(value)
        return
    if setting_type == SettingType.SECRET.value:
        validate_secret_value(value)
        return
    _fail(f"Unsupported setting type: {setting_type}.", "invalid_setting_type")


def validate_retention_policy(strategy: str, values: dict[str, Any]) -> None:
    validate_retention_strategy(strategy)
    if not isinstance(values, dict) or not values:
        _fail("Retention policy values must be a non-empty mapping.", "invalid_retention_values")
    if strategy == RetentionStrategy.COUNT.value:
        count = values.get("count")
        if not isinstance(count, int) or count < 1:
            _fail("Retention count must be a positive integer.", "invalid_retention_values")
        return
    if strategy == RetentionStrategy.AGE.value:
        unit = values.get("unit")
        amount = values.get("amount")
        validate_retention_unit(unit)
        if not isinstance(amount, int) or amount < 1:
            _fail("Retention age amount must be a positive integer.", "invalid_retention_values")
        return
    if strategy == RetentionStrategy.GFS.value:
        for key in ("daily", "weekly", "monthly", "yearly"):
            amount = values.get(key, 0)
            if not isinstance(amount, int) or amount < 0:
                _fail("GFS retention values must be non-negative integers.", "invalid_retention_values")
        if not any(values.get(key, 0) > 0 for key in ("daily", "weekly", "monthly", "yearly")):
            _fail("GFS retention requires at least one positive tier.", "invalid_retention_values")
        return
    if strategy == RetentionStrategy.SIZE.value:
        max_bytes = values.get("max_bytes")
        validate_byte_size(max_bytes, "max_bytes")
        if max_bytes < 1:
            _fail("Retention max_bytes must be positive.", "invalid_retention_values")
        return
    _fail("Unsupported retention strategy.", "invalid_retention_values")


def validate_risk_scoring(likelihood: int, impact: int) -> None:
    if not isinstance(likelihood, int) or not (ConfigDefaults.RISK_SCORE_LIKELIHOOD_MIN <= likelihood <= ConfigDefaults.RISK_SCORE_LIKELIHOOD_MAX):
        _fail("Risk likelihood out of range.", "invalid_likelihood")
    if not isinstance(impact, int) or not (ConfigDefaults.RISK_SCORE_IMPACT_MIN <= impact <= ConfigDefaults.RISK_SCORE_IMPACT_MAX):
        _fail("Risk impact out of range.", "invalid_impact")


def validate_timezone(value: str) -> None:
    from zoneinfo import ZoneInfo

    validate_non_empty(value, "timezone")
    try:
        ZoneInfo(value)
    except Exception:
        _fail("Invalid timezone identifier.", "invalid_timezone")


def validate_currency(value: str) -> None:
    validate_non_empty(value, "currency")
    if not _compile(r"^[A-Z]{3}$").match(value):
        _fail("currency must be an ISO 4217 code.", "invalid_currency")


def validate_locale(value: str) -> None:
    validate_non_empty(value, "locale")
    if not _compile(r"^[a-z]{2}(-[A-Z]{2})?$").match(value):
        _fail("locale must be a valid language tag.", "invalid_locale")


def validate_percentage(value: float, field: str = "percentage") -> None:
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        _fail(f"{field} must be numeric.", "invalid_type")
    if value < 0 or value > 100:
        _fail(f"{field} must be between 0 and 100.", "invalid_percentage")


def validate_future_timestamp(value: Any, field: str = "timestamp") -> None:
    if value is None:
        return
    if value < timezone.now():
        _fail(f"{field} must be in the future.", "invalid_timestamp")


def validate_past_timestamp(value: Any, field: str = "timestamp") -> None:
    if value is None:
        return
    if value > timezone.now():
        _fail(f"{field} must be in the past.", "invalid_timestamp")


def validate_positive_integer(value: Any, field: str = "value") -> None:
    if not isinstance(value, int) or isinstance(value, bool) or value < 1:
        _fail(f"{field} must be a positive integer.", "invalid_integer")


def validate_non_negative_integer(value: Any, field: str = "value") -> None:
    if not isinstance(value, int) or isinstance(value, bool) or value < 0:
        _fail(f"{field} must be a non-negative integer.", "invalid_integer")


def validate_choice(value: Any, allowed: Iterable[Any], field: str = "value") -> None:
    if value not in set(allowed):
        _fail(f"{field} has an invalid choice: {value}.", "invalid_choice")


module_label_validator = RegexValidator(regex=ConfigDefaults.MODULE_LABEL_PATTERN, message="Invalid module label.", code="invalid_label")
setting_key_validator = RegexValidator(regex=ConfigDefaults.SETTING_KEY_PATTERN, message="Invalid setting key.", code="invalid_key")
feature_flag_key_validator = RegexValidator(regex=ConfigDefaults.FEATURE_FLAG_KEY_PATTERN, message="Invalid feature flag key.", code="invalid_key")
tenant_slug_validator = RegexValidator(regex=ConfigDefaults.TENANT_SLUG_PATTERN, message="Invalid tenant slug.", code="invalid_slug")
storage_backend_name_validator = RegexValidator(regex=ConfigDefaults.STORAGE_BACKEND_NAME_PATTERN, message="Invalid storage backend name.", code="invalid_name")
version_validator = RegexValidator(regex=ConfigDefaults.VERSION_PATTERN, message="Invalid version.", code="invalid_version")
tape_label_validator = RegexValidator(regex=ConfigDefaults.TAPE_LABEL_PATTERN, message="Invalid tape label.", code="invalid_tape_label")