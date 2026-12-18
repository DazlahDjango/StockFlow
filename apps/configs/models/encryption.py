from __future__ import annotations

from django.db import models

from apps.configs.constants import ConfigDefaults, KeyAlgorithm, KeyProviderType, KeyPurpose, KeyRotationTrigger, KeyStatus
from apps.configs.managers.encryption import EncryptionKeyManager, KeyProviderConfigManager, KeyRotationManager, KeyVersionManager
from apps.configs.validators import validate_key_algorithm, validate_key_check_value, validate_key_provider_type


class KeyProviderConfig(models.Model):
    name = models.CharField(max_length=128, unique=True, db_index=True)
    provider_type = models.CharField(max_length=32, choices=KeyProviderType.choices(), db_index=True)
    is_enabled = models.BooleanField(default=True, db_index=True)
    is_primary = models.BooleanField(default=False, db_index=True)
    priority = models.IntegerField(default=100, db_index=True)
    is_healthy = models.BooleanField(default=True, db_index=True)
    last_checked_at = models.DateTimeField(null=True, blank=True, db_index=True)
    last_error = models.TextField(blank=True, default="")
    tenant_id = models.CharField(max_length=64, blank=True, default="", db_index=True)
    supported_purposes = models.JSONField(default=list, blank=True)
    encrypted_config = models.TextField(blank=True, default="")
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    objects = KeyProviderConfigManager()

    class Meta:
        db_table = "configs_key_provider_config"
        verbose_name = "Key Provider Config"
        verbose_name_plural = "Key Provider Configurations"
        ordering = ("-is_primary", "priority", "name", "id")
        indexes = [models.Index(fields=["provider_type", "is_enabled"]), models.Index(fields=["is_primary", "is_enabled"]), models.Index(fields=["tenant_id"])]

    def __str__(self) -> str:
        return f"{self.name} ({self.provider_type})"

    def clean(self) -> None:
        validate_key_provider_type(self.provider_type)

    def supports_purpose(self, purpose: str) -> bool:
        if not self.supported_purposes:
            return True
        return purpose in self.supported_purposes

    def is_global(self) -> bool:
        return not self.tenant_id


class EncryptionKey(models.Model):
    name = models.CharField(max_length=128, db_index=True)
    purpose = models.CharField(max_length=16, choices=KeyPurpose.choices(), db_index=True)
    algorithm = models.CharField(max_length=32, choices=KeyAlgorithm.choices(), default=KeyAlgorithm.AES_256_GCM.value)
    status = models.CharField(max_length=16, choices=KeyStatus.choices(), default=KeyStatus.ACTIVE.value, db_index=True)
    provider_config = models.ForeignKey(KeyProviderConfig, on_delete=models.PROTECT, related_name="keys", null=True, blank=True)
    external_key_id = models.CharField(max_length=256, blank=True, default="", db_index=True)
    tenant_id = models.CharField(max_length=64, blank=True, default="", db_index=True)
    expires_at = models.DateTimeField(null=True, blank=True, db_index=True)
    next_rotation_at = models.DateTimeField(null=True, blank=True, db_index=True)
    retired_at = models.DateTimeField(null=True, blank=True)
    compromised_at = models.DateTimeField(null=True, blank=True, db_index=True)
    destroyed_at = models.DateTimeField(null=True, blank=True)
    compromise_reason = models.TextField(blank=True, default="")
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    objects = EncryptionKeyManager()

    class Meta:
        db_table = "configs_encryption_key"
        verbose_name = "Encryption Key"
        verbose_name_plural = "Encryption Keys"
        ordering = ("purpose", "-created_at", "-id")
        indexes = [models.Index(fields=["purpose", "status"]), models.Index(fields=["provider_config", "status"]), models.Index(fields=["tenant_id", "purpose"]), models.Index(fields=["next_rotation_at", "status"]), models.Index(fields=["external_key_id"])]

    def __str__(self) -> str:
        return f"{self.name} ({self.purpose}/{self.status})"

    def clean(self) -> None:
        validate_key_algorithm(self.algorithm)

    def is_usable(self) -> bool:
        return self.status in (KeyStatus.ACTIVE.value, KeyStatus.ROTATING.value)

    def is_compromised(self) -> bool:
        return self.status == KeyStatus.COMPROMISED.value

    def is_global(self) -> bool:
        return not self.tenant_id


class KeyVersion(models.Model):
    encryption_key = models.ForeignKey(EncryptionKey, on_delete=models.CASCADE, related_name="versions")
    version_number = models.PositiveIntegerField(default=1)
    wrapped_material = models.TextField(blank=True, default="")
    key_check_value = models.CharField(max_length=ConfigDefaults.KEY_CHECK_VALUE_LENGTH, blank=True, default="")
    is_active = models.BooleanField(default=True, db_index=True)
    is_compromised = models.BooleanField(default=False, db_index=True)
    retired_at = models.DateTimeField(null=True, blank=True)
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    objects = KeyVersionManager()

    class Meta:
        db_table = "configs_key_version"
        verbose_name = "Key Version"
        verbose_name_plural = "Key Versions"
        ordering = ("encryption_key_id", "-version_number", "-id")
        constraints = [models.UniqueConstraint(fields=["encryption_key", "version_number"], name="configs_unique_key_version")]
        indexes = [models.Index(fields=["encryption_key", "is_active"]), models.Index(fields=["key_check_value"])]

    def __str__(self) -> str:
        return f"{self.encryption_key_id}:v{self.version_number}"

    def clean(self) -> None:
        if self.key_check_value:
            validate_key_check_value(self.key_check_value)

    def is_wrapped(self) -> bool:
        return bool(self.wrapped_material)


class KeyRotation(models.Model):
    encryption_key = models.ForeignKey(EncryptionKey, on_delete=models.CASCADE, related_name="rotations")
    trigger = models.CharField(max_length=16, choices=KeyRotationTrigger.choices(), db_index=True)
    status = models.CharField(max_length=16, default="running", db_index=True)
    new_version = models.ForeignKey(KeyVersion, on_delete=models.SET_NULL, null=True, blank=True, related_name="rotations")
    started_at = models.DateTimeField(null=True, blank=True, db_index=True)
    completed_at = models.DateTimeField(null=True, blank=True, db_index=True)
    rewrap_required = models.BooleanField(default=False)
    rewrap_completed_at = models.DateTimeField(null=True, blank=True)
    error_message = models.TextField(blank=True, default="")
    details = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    objects = KeyRotationManager()

    class Meta:
        db_table = "configs_key_rotation"
        verbose_name = "Key Rotation"
        verbose_name_plural = "Key Rotations"
        ordering = ("-created_at", "-id")
        indexes = [models.Index(fields=["encryption_key", "status"]), models.Index(fields=["trigger", "status"]), models.Index(fields=["rewrap_required", "rewrap_completed_at"])]

    def __str__(self) -> str:
        return f"rotation#{self.id} for key {self.encryption_key_id} ({self.trigger})"

    def is_succeeded(self) -> bool:
        return self.status == "succeeded"

    def is_rewrap_pending(self) -> bool:
        return self.rewrap_required and self.rewrap_completed_at is None