from __future__ import annotations

from typing import Any

from django.utils import timezone

from apps.configs.constants import KeyPurpose, KeyStatus
from apps.configs.querysets.base import TimestampedQuerySet


class KeyProviderConfigQuerySet(TimestampedQuerySet):
    def enabled(self) -> "KeyProviderConfigQuerySet":
        return self.filter(is_enabled=True)

    def disabled(self) -> "KeyProviderConfigQuerySet":
        return self.filter(is_enabled=False)

    def by_name(self, name: str) -> "KeyProviderConfigQuerySet":
        if not name:
            return self.none()
        return self.filter(name=name)

    def by_provider_type(self, provider_type: str) -> "KeyProviderConfigQuerySet":
        return self.filter(provider_type=provider_type)

    def local_crypto(self) -> "KeyProviderConfigQuerySet":
        return self.by_provider_type("local_crypto")

    def aws_kms(self) -> "KeyProviderConfigQuerySet":
        return self.by_provider_type("aws_kms")

    def gcp_kms(self) -> "KeyProviderConfigQuerySet":
        return self.by_provider_type("gcp_kms")

    def azure_kv(self) -> "KeyProviderConfigQuerySet":
        return self.by_provider_type("azure_kv")

    def vault(self) -> "KeyProviderConfigQuerySet":
        return self.by_provider_type("vault")

    def primary(self) -> "KeyProviderConfigQuerySet":
        return self.filter(is_primary=True)

    def ordered_by_priority(self) -> "KeyProviderConfigQuerySet":
        return self.order_by("-is_primary", "priority", "name", "id")

    def healthy(self) -> "KeyProviderConfigQuerySet":
        return self.filter(is_healthy=True)

    def unhealthy(self) -> "KeyProviderConfigQuerySet":
        return self.filter(is_healthy=False)

    def default(self) -> Any:
        return self.enabled().ordered_by_priority().first()

    def needs_health_check(self, *, older_than_seconds: int) -> "KeyProviderConfigQuerySet":
        cutoff = timezone.now() - timezone.timedelta(seconds=older_than_seconds)
        return self.enabled().filter(last_checked_at__isnull=True) | self.enabled().filter(last_checked_at__lt=cutoff)

    def by_tenant(self, tenant_id: str) -> "KeyProviderConfigQuerySet":
        if not tenant_id:
            return self.none()
        return self.filter(tenant_id=tenant_id)

    def global_scope(self) -> "KeyProviderConfigQuerySet":
        return self.filter(tenant_id__isnull=True)


class EncryptionKeyQuerySet(TimestampedQuerySet):
    def active(self) -> "EncryptionKeyQuerySet":
        return self.filter(status=KeyStatus.ACTIVE.value)

    def rotating(self) -> "EncryptionKeyQuerySet":
        return self.filter(status=KeyStatus.ROTATING.value)

    def retired(self) -> "EncryptionKeyQuerySet":
        return self.filter(status=KeyStatus.RETIRED.value)

    def compromised(self) -> "EncryptionKeyQuerySet":
        return self.filter(status=KeyStatus.COMPROMISED.value)

    def destroyed(self) -> "EncryptionKeyQuerySet":
        return self.filter(status=KeyStatus.DESTROYED.value)

    def usable(self) -> "EncryptionKeyQuerySet":
        return self.filter(status__in=(KeyStatus.ACTIVE.value, KeyStatus.ROTATING.value))

    def by_purpose(self, purpose: str) -> "EncryptionKeyQuerySet":
        return self.filter(purpose=purpose)

    def backup_keys(self) -> "EncryptionKeyQuerySet":
        return self.by_purpose(KeyPurpose.BACKUP.value)

    def config_keys(self) -> "EncryptionKeyQuerySet":
        return self.by_purpose(KeyPurpose.CONFIG.value)

    def credential_keys(self) -> "EncryptionKeyQuerySet":
        return self.by_purpose(KeyPurpose.CREDENTIAL.value)

    def field_keys(self) -> "EncryptionKeyQuerySet":
        return self.by_purpose(KeyPurpose.FIELD.value)

    def master_keys(self) -> "EncryptionKeyQuerySet":
        return self.by_purpose(KeyPurpose.MASTER.value)

    def dek_keys(self) -> "EncryptionKeyQuerySet":
        return self.by_purpose(KeyPurpose.DEK.value)

    def kek_keys(self) -> "EncryptionKeyQuerySet":
        return self.by_purpose(KeyPurpose.KEK.value)

    def by_provider(self, provider_config_id: int) -> "EncryptionKeyQuerySet":
        return self.filter(provider_config_id=provider_config_id)

    def by_provider_type(self, provider_type: str) -> "EncryptionKeyQuerySet":
        return self.filter(provider_config__provider_type=provider_type)

    def by_name(self, name: str) -> "EncryptionKeyQuerySet":
        if not name:
            return self.none()
        return self.filter(name=name)

    def by_key_id_external(self, external_key_id: str) -> "EncryptionKeyQuerySet":
        if not external_key_id:
            return self.none()
        return self.filter(external_key_id=external_key_id)

    def by_tenant(self, tenant_id: str) -> "EncryptionKeyQuerySet":
        if not tenant_id:
            return self.none()
        return self.filter(tenant_id=tenant_id)

    def global_scope(self) -> "EncryptionKeyQuerySet":
        return self.filter(tenant_id__isnull=True)

    def latest(self) -> Any:
        return self.order_by("-created_at", "-id").first()

    def latest_for_purpose(self, purpose: str) -> Any:
        return self.by_purpose(purpose).usable().order_by("-created_at", "-id").first()

    def current_master(self) -> Any:
        return self.master_keys().usable().order_by("-created_at", "-id").first()

    def expiring_before(self, moment: Any) -> "EncryptionKeyQuerySet":
        return self.usable().filter(expires_at__isnull=False, expires_at__lte=moment)

    def expiring_within_days(self, days: int) -> "EncryptionKeyQuerySet":
        cutoff = timezone.now() + timezone.timedelta(days=days)
        return self.expiring_before(cutoff)

    def expired(self, moment: Any = None) -> "EncryptionKeyQuerySet":
        reference = moment or timezone.now()
        return self.usable().filter(expires_at__isnull=False, expires_at__lt=reference)

    def rotation_due(self, moment: Any = None) -> "EncryptionKeyQuerySet":
        reference = moment or timezone.now()
        return self.usable().filter(next_rotation_at__isnull=False, next_rotation_at__lte=reference)

    def rotation_overdue(self, moment: Any = None) -> "EncryptionKeyQuerySet":
        reference = moment or timezone.now()
        return self.usable().filter(next_rotation_at__isnull=False, next_rotation_at__lt=reference)

    def compromised_since(self, moment: Any) -> "EncryptionKeyQuerySet":
        return self.compromised().filter(compromised_at__gte=moment)

    def needs_rotation(self) -> "EncryptionKeyQuerySet":
        return self.rotation_due()

    def by_algorithm(self, algorithm: str) -> "EncryptionKeyQuerySet":
        return self.filter(algorithm=algorithm)

    def with_versions(self) -> "EncryptionKeyQuerySet":
        return self.filter(versions__isnull=False).distinct()

    def without_versions(self) -> "EncryptionKeyQuerySet":
        return self.filter(versions__isnull=True)

    def ordered_by_purpose(self) -> "EncryptionKeyQuerySet":
        return self.order_by("purpose", "-created_at", "-id")


class KeyVersionQuerySet(TimestampedQuerySet):
    def by_key(self, encryption_key_id: int) -> "KeyVersionQuerySet":
        return self.filter(encryption_key_id=encryption_key_id)

    def active(self) -> "KeyVersionQuerySet":
        return self.filter(is_active=True)

    def inactive(self) -> "KeyVersionQuerySet":
        return self.filter(is_active=False)

    def by_version_number(self, version_number: int) -> "KeyVersionQuerySet":
        return self.filter(version_number=version_number)

    def latest(self) -> Any:
        return self.order_by("-version_number", "-id").first()

    def latest_for_key(self, encryption_key_id: int) -> Any:
        return self.by_key(encryption_key_id).order_by("-version_number", "-id").first()

    def active_for_key(self, encryption_key_id: int) -> Any:
        return self.by_key(encryption_key_id).active().order_by("-version_number", "-id").first()

    def retired(self) -> "KeyVersionQuerySet":
        return self.filter(retired_at__isnull=False)

    def not_retired(self) -> "KeyVersionQuerySet":
        return self.filter(retired_at__isnull=True)

    def wrapped(self) -> "KeyVersionQuerySet":
        return self.exclude(wrapped_material="")

    def unwrapped(self) -> "KeyVersionQuerySet":
        return self.filter(wrapped_material="")

    def compromised(self) -> "KeyVersionQuerySet":
        return self.filter(is_compromised=True)

    def ordered_by_version_desc(self) -> "KeyVersionQuerySet":
        return self.order_by("-version_number", "-id")

    def by_check_value(self, key_check_value: str) -> "KeyVersionQuerySet":
        if not key_check_value:
            return self.none()
        return self.filter(key_check_value=key_check_value)


class KeyRotationQuerySet(TimestampedQuerySet):
    def by_key(self, encryption_key_id: int) -> "KeyRotationQuerySet":
        return self.filter(encryption_key_id=encryption_key_id)

    def by_trigger(self, trigger: str) -> "KeyRotationQuerySet":
        return self.filter(trigger=trigger)

    def scheduled(self) -> "KeyRotationQuerySet":
        return self.by_trigger("scheduled")

    def manual(self) -> "KeyRotationQuerySet":
        return self.by_trigger("manual")

    def expiry(self) -> "KeyRotationQuerySet":
        return self.by_trigger("expiry")

    def compromise(self) -> "KeyRotationQuerySet":
        return self.by_trigger("compromise")

    def policy(self) -> "KeyRotationQuerySet":
        return self.by_trigger("policy")

    def succeeded(self) -> "KeyRotationQuerySet":
        return self.filter(status="succeeded")

    def failed(self) -> "KeyRotationQuerySet":
        return self.filter(status="failed")

    def running(self) -> "KeyRotationQuerySet":
        return self.filter(status="running")

    def latest_for_key(self, encryption_key_id: int) -> Any:
        return self.by_key(encryption_key_id).order_by("-started_at", "-id").first()

    def started_since(self, moment: Any) -> "KeyRotationQuerySet":
        return self.filter(started_at__gte=moment)

    def completed_since(self, moment: Any) -> "KeyRotationQuerySet":
        return self.filter(completed_at__gte=moment)

    def rewrap_pending(self) -> "KeyRotationQuerySet":
        return self.filter(rewrap_required=True, rewrap_completed_at__isnull=True)

    def ordered_newest(self) -> "KeyRotationQuerySet":
        return self.order_by("-created_at", "-id")