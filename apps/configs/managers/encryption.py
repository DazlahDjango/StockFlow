from __future__ import annotations

from typing import Any

from django.utils import timezone

from apps.configs.constants import KeyPurpose, KeyStatus
from apps.configs.managers.base import TimestampedManagerBase
from apps.configs.querysets.encryption import EncryptionKeyQuerySet, KeyProviderConfigQuerySet, KeyRotationQuerySet, KeyVersionQuerySet


class KeyProviderConfigManager(TimestampedManagerBase):
    def get_queryset(self) -> KeyProviderConfigQuerySet:
        return KeyProviderConfigQuerySet(self.model, using=self._db)

    def enabled(self) -> KeyProviderConfigQuerySet:
        return self.get_queryset().enabled()

    def disabled(self) -> KeyProviderConfigQuerySet:
        return self.get_queryset().disabled()

    def by_name(self, name: str) -> KeyProviderConfigQuerySet:
        return self.get_queryset().by_name(name)

    def by_provider_type(self, provider_type: str) -> KeyProviderConfigQuerySet:
        return self.get_queryset().by_provider_type(provider_type)

    def local_crypto(self) -> KeyProviderConfigQuerySet:
        return self.get_queryset().local_crypto()

    def aws_kms(self) -> KeyProviderConfigQuerySet:
        return self.get_queryset().aws_kms()

    def gcp_kms(self) -> KeyProviderConfigQuerySet:
        return self.get_queryset().gcp_kms()

    def azure_kv(self) -> KeyProviderConfigQuerySet:
        return self.get_queryset().azure_kv()

    def vault(self) -> KeyProviderConfigQuerySet:
        return self.get_queryset().vault()

    def primary(self) -> KeyProviderConfigQuerySet:
        return self.get_queryset().primary()

    def ordered_by_priority(self) -> KeyProviderConfigQuerySet:
        return self.get_queryset().ordered_by_priority()

    def healthy(self) -> KeyProviderConfigQuerySet:
        return self.get_queryset().healthy()

    def unhealthy(self) -> KeyProviderConfigQuerySet:
        return self.get_queryset().unhealthy()

    def default(self) -> Any:
        return self.get_queryset().default()

    def needs_health_check(self, *, older_than_seconds: int) -> KeyProviderConfigQuerySet:
        return self.get_queryset().needs_health_check(older_than_seconds=older_than_seconds)

    def by_tenant(self, tenant_id: str) -> KeyProviderConfigQuerySet:
        return self.get_queryset().by_tenant(tenant_id)

    def global_scope(self) -> KeyProviderConfigQuerySet:
        return self.get_queryset().global_scope()

    def get_by_name(self, name: str) -> Any:
        return self.by_name(name).first()

    def require_by_name(self, name: str) -> Any:
        provider = self.get_by_name(name)
        if provider is None:
            raise self.model.DoesNotExist(f"KeyProviderConfig '{name}' does not exist.")
        return provider

    def set_primary(self, provider_id: int) -> int:
        self.primary().update(is_primary=False)
        return self.filter(id=provider_id).update(is_primary=True)

    def mark_healthy(self, provider_id: int) -> int:
        return self.filter(id=provider_id).update(is_healthy=True, last_checked_at=timezone.now(), last_error="")

    def mark_unhealthy(self, provider_id: int, *, reason: str = "") -> int:
        return self.filter(id=provider_id).update(is_healthy=False, last_checked_at=timezone.now(), last_error=reason)

    def active_provider(self) -> Any:
        primary = self.primary().enabled().ordered_by_priority().first()
        if primary is not None:
            return primary
        return self.default()

    def providers_for_purpose(self, purpose: str) -> list[Any]:
        return list(self.enabled().filter(supported_purposes__contains=[purpose]).ordered_by_priority())


class EncryptionKeyManager(TimestampedManagerBase):
    def get_queryset(self) -> EncryptionKeyQuerySet:
        return EncryptionKeyQuerySet(self.model, using=self._db)

    def active(self) -> EncryptionKeyQuerySet:
        return self.get_queryset().active()

    def rotating(self) -> EncryptionKeyQuerySet:
        return self.get_queryset().rotating()

    def retired(self) -> EncryptionKeyQuerySet:
        return self.get_queryset().retired()

    def compromised(self) -> EncryptionKeyQuerySet:
        return self.get_queryset().compromised()

    def destroyed(self) -> EncryptionKeyQuerySet:
        return self.get_queryset().destroyed()

    def usable(self) -> EncryptionKeyQuerySet:
        return self.get_queryset().usable()

    def by_purpose(self, purpose: str) -> EncryptionKeyQuerySet:
        return self.get_queryset().by_purpose(purpose)

    def backup_keys(self) -> EncryptionKeyQuerySet:
        return self.get_queryset().backup_keys()

    def config_keys(self) -> EncryptionKeyQuerySet:
        return self.get_queryset().config_keys()

    def credential_keys(self) -> EncryptionKeyQuerySet:
        return self.get_queryset().credential_keys()

    def field_keys(self) -> EncryptionKeyQuerySet:
        return self.get_queryset().field_keys()

    def master_keys(self) -> EncryptionKeyQuerySet:
        return self.get_queryset().master_keys()

    def dek_keys(self) -> EncryptionKeyQuerySet:
        return self.get_queryset().dek_keys()

    def kek_keys(self) -> EncryptionKeyQuerySet:
        return self.get_queryset().kek_keys()

    def by_provider(self, provider_config_id: int) -> EncryptionKeyQuerySet:
        return self.get_queryset().by_provider(provider_config_id)

    def by_provider_type(self, provider_type: str) -> EncryptionKeyQuerySet:
        return self.get_queryset().by_provider_type(provider_type)

    def by_name(self, name: str) -> EncryptionKeyQuerySet:
        return self.get_queryset().by_name(name)

    def by_key_id_external(self, external_key_id: str) -> EncryptionKeyQuerySet:
        return self.get_queryset().by_key_id_external(external_key_id)

    def by_tenant(self, tenant_id: str) -> EncryptionKeyQuerySet:
        return self.get_queryset().by_tenant(tenant_id)

    def global_scope(self) -> EncryptionKeyQuerySet:
        return self.get_queryset().global_scope()

    def latest(self) -> Any:
        return self.get_queryset().latest()

    def latest_for_purpose(self, purpose: str) -> Any:
        return self.get_queryset().latest_for_purpose(purpose)

    def current_master(self) -> Any:
        return self.get_queryset().current_master()

    def expiring_before(self, moment: Any) -> EncryptionKeyQuerySet:
        return self.get_queryset().expiring_before(moment)

    def expiring_within_days(self, days: int) -> EncryptionKeyQuerySet:
        return self.get_queryset().expiring_within_days(days)

    def expired(self, moment: Any = None) -> EncryptionKeyQuerySet:
        return self.get_queryset().expired(moment=moment)

    def rotation_due(self, moment: Any = None) -> EncryptionKeyQuerySet:
        return self.get_queryset().rotation_due(moment=moment)

    def rotation_overdue(self, moment: Any = None) -> EncryptionKeyQuerySet:
        return self.get_queryset().rotation_overdue(moment=moment)

    def compromised_since(self, moment: Any) -> EncryptionKeyQuerySet:
        return self.get_queryset().compromised_since(moment)

    def needs_rotation(self) -> EncryptionKeyQuerySet:
        return self.get_queryset().needs_rotation()

    def by_algorithm(self, algorithm: str) -> EncryptionKeyQuerySet:
        return self.get_queryset().by_algorithm(algorithm)

    def with_versions(self) -> EncryptionKeyQuerySet:
        return self.get_queryset().with_versions()

    def without_versions(self) -> EncryptionKeyQuerySet:
        return self.get_queryset().without_versions()

    def ordered_by_purpose(self) -> EncryptionKeyQuerySet:
        return self.get_queryset().ordered_by_purpose()

    def get_by_name(self, name: str) -> Any:
        return self.by_name(name).first()

    def mark_rotating(self, key_id: int) -> int:
        return self.filter(id=key_id).update(status=KeyStatus.ROTATING.value)

    def mark_active(self, key_id: int) -> int:
        return self.filter(id=key_id).update(status=KeyStatus.ACTIVE.value)

    def mark_retired(self, key_id: int) -> int:
        return self.filter(id=key_id).update(status=KeyStatus.RETIRED.value, retired_at=timezone.now())

    def mark_compromised(self, key_id: int, *, reason: str = "") -> int:
        return self.filter(id=key_id).update(status=KeyStatus.COMPROMISED.value, compromised_at=timezone.now(), compromise_reason=reason)

    def mark_destroyed(self, key_id: int) -> int:
        return self.filter(id=key_id).update(status=KeyStatus.DESTROYED.value, destroyed_at=timezone.now())

    def schedule_rotation(self, key_id: int, *, next_rotation_at: Any) -> int:
        return self.filter(id=key_id).update(next_rotation_at=next_rotation_at)

    def resolve_active_for_purpose(self, purpose: str, tenant_id: str | None = None) -> Any:
        queryset = self.usable().by_purpose(purpose)
        if tenant_id is not None:
            tenant_key = queryset.by_tenant(tenant_id).order_by("-created_at", "-id").first()
            if tenant_key is not None:
                return tenant_key
        return queryset.global_scope().order_by("-created_at", "-id").first()

    def active_purposes_missing_key(self, purposes: list[str]) -> list[str]:
        missing: list[str] = []
        for purpose in purposes:
            if not self.usable().by_purpose(purpose).exists():
                missing.append(purpose)
        return missing

    def count_by_status(self) -> dict[str, int]:
        from django.db.models import Count

        return dict(self.values_list("status").annotate(total=Count("id")))

    def count_by_purpose(self) -> dict[str, int]:
        from django.db.models import Count

        return dict(self.values_list("purpose").annotate(total=Count("id")))

    def purge_destroyed_before(self, cutoff: Any) -> int:
        return self.destroyed().filter(destroyed_at__lt=cutoff).delete()[0]


class KeyVersionManager(TimestampedManagerBase):
    def get_queryset(self) -> KeyVersionQuerySet:
        return KeyVersionQuerySet(self.model, using=self._db)

    def by_key(self, encryption_key_id: int) -> KeyVersionQuerySet:
        return self.get_queryset().by_key(encryption_key_id)

    def active(self) -> KeyVersionQuerySet:
        return self.get_queryset().active()

    def inactive(self) -> KeyVersionQuerySet:
        return self.get_queryset().inactive()

    def by_version_number(self, version_number: int) -> KeyVersionQuerySet:
        return self.get_queryset().by_version_number(version_number)

    def latest(self) -> Any:
        return self.get_queryset().latest()

    def latest_for_key(self, encryption_key_id: int) -> Any:
        return self.get_queryset().latest_for_key(encryption_key_id)

    def active_for_key(self, encryption_key_id: int) -> Any:
        return self.get_queryset().active_for_key(encryption_key_id)

    def retired(self) -> KeyVersionQuerySet:
        return self.get_queryset().retired()

    def not_retired(self) -> KeyVersionQuerySet:
        return self.get_queryset().not_retired()

    def wrapped(self) -> KeyVersionQuerySet:
        return self.get_queryset().wrapped()

    def unwrapped(self) -> KeyVersionQuerySet:
        return self.get_queryset().unwrapped()

    def compromised(self) -> KeyVersionQuerySet:
        return self.get_queryset().compromised()

    def ordered_by_version_desc(self) -> KeyVersionQuerySet:
        return self.get_queryset().ordered_by_version_desc()

    def by_check_value(self, key_check_value: str) -> KeyVersionQuerySet:
        return self.get_queryset().by_check_value(key_check_value)

    def next_version_number(self, encryption_key_id: int) -> int:
        from django.db.models import Max

        current = self.by_key(encryption_key_id).aggregate(max_version=Max("version_number")).get("max_version")
        return int(current or 0) + 1

    def create_version(self, *, encryption_key_id: int, wrapped_material: str, key_check_value: str, defaults: dict[str, Any] | None = None) -> Any:
        version_number = self.next_version_number(encryption_key_id)
        payload = {"encryption_key_id": encryption_key_id, "version_number": version_number, "wrapped_material": wrapped_material, "key_check_value": key_check_value, "is_active": True}
        if defaults:
            payload.update(defaults)
        return self.create(**payload)

    def activate_version(self, version_id: int) -> int:
        from django.utils import timezone

        version = self.filter(id=version_id).first()
        if version is None:
            return 0
        self.by_key(version.encryption_key_id).active().exclude(id=version_id).update(is_active=False, retired_at=timezone.now())
        return self.filter(id=version_id).update(is_active=True)

    def retire_version(self, version_id: int) -> int:
        from django.utils import timezone

        return self.filter(id=version_id).update(is_active=False, retired_at=timezone.now())

    def retire_older_versions(self, encryption_key_id: int, *, keep_last: int = 1) -> int:
        from django.utils import timezone

        ordered_ids = list(self.by_key(encryption_key_id).not_retired().order_by("-version_number", "-id").values_list("id", flat=True))
        to_retire = ordered_ids[keep_last:]
        if not to_retire:
            return 0
        return self.filter(id__in=to_retire).update(is_active=False, retired_at=timezone.now())

    def mark_compromised(self, version_id: int) -> int:
        return self.filter(id=version_id).update(is_compromised=True, is_active=False)

    def count_versions_for_key(self, encryption_key_id: int) -> int:
        return self.by_key(encryption_key_id).count()

    def latest_wrapped_for_key(self, encryption_key_id: int) -> Any:
        return self.by_key(encryption_key_id).wrapped().order_by("-version_number", "-id").first()


class KeyRotationManager(TimestampedManagerBase):
    def get_queryset(self) -> KeyRotationQuerySet:
        return KeyRotationQuerySet(self.model, using=self._db)

    def by_key(self, encryption_key_id: int) -> KeyRotationQuerySet:
        return self.get_queryset().by_key(encryption_key_id)

    def by_trigger(self, trigger: str) -> KeyRotationQuerySet:
        return self.get_queryset().by_trigger(trigger)

    def scheduled(self) -> KeyRotationQuerySet:
        return self.get_queryset().scheduled()

    def manual(self) -> KeyRotationQuerySet:
        return self.get_queryset().manual()

    def expiry(self) -> KeyRotationQuerySet:
        return self.get_queryset().expiry()

    def compromise(self) -> KeyRotationQuerySet:
        return self.get_queryset().compromise()

    def policy(self) -> KeyRotationQuerySet:
        return self.get_queryset().policy()

    def succeeded(self) -> KeyRotationQuerySet:
        return self.get_queryset().succeeded()

    def failed(self) -> KeyRotationQuerySet:
        return self.get_queryset().failed()

    def running(self) -> KeyRotationQuerySet:
        return self.get_queryset().running()

    def latest_for_key(self, encryption_key_id: int) -> Any:
        return self.get_queryset().latest_for_key(encryption_key_id)

    def started_since(self, moment: Any) -> KeyRotationQuerySet:
        return self.get_queryset().started_since(moment)

    def completed_since(self, moment: Any) -> KeyRotationQuerySet:
        return self.get_queryset().completed_since(moment)

    def rewrap_pending(self) -> KeyRotationQuerySet:
        return self.get_queryset().rewrap_pending()

    def ordered_newest(self) -> KeyRotationQuerySet:
        return self.get_queryset().ordered_newest()

    def start_rotation(self, *, encryption_key_id: int, trigger: str, defaults: dict[str, Any] | None = None) -> Any:
        payload = {"encryption_key_id": encryption_key_id, "trigger": trigger, "status": "running", "started_at": timezone.now()}
        if defaults:
            payload.update(defaults)
        return self.create(**payload)

    def complete_rotation(self, rotation_id: int, *, new_version_id: int | None = None, rewrap_required: bool = False) -> int:
        from django.utils import timezone

        payload = {"status": "succeeded", "completed_at": timezone.now(), "rewrap_required": rewrap_required}
        if new_version_id is not None:
            payload["new_version_id"] = new_version_id
        return self.filter(id=rotation_id).update(**payload)

    def fail_rotation(self, rotation_id: int, *, error: str) -> int:
        from django.utils import timezone

        return self.filter(id=rotation_id).update(status="failed", completed_at=timezone.now(), error_message=error)

    def complete_rewrap(self, rotation_id: int) -> int:
        from django.utils import timezone

        return self.filter(id=rotation_id).update(rewrap_completed_at=timezone.now())

    def latest_successful_for_key(self, encryption_key_id: int) -> Any:
        return self.by_key(encryption_key_id).succeeded().order_by("-completed_at", "-id").first()

    def rotation_history_for_key(self, encryption_key_id: int) -> list[Any]:
        return list(self.by_key(encryption_key_id).ordered_newest())