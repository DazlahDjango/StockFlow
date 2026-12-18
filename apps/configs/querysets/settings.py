from __future__ import annotations

from typing import Any

from apps.configs.constants import FeatureFlagRollout, SettingScope, SettingType
from apps.configs.querysets.base import SoftDeleteQuerySet, TimestampedQuerySet


class SettingDefinitionQuerySet(SoftDeleteQuerySet):
    def enabled(self) -> "SettingDefinitionQuerySet":
        return self.filter(is_enabled=True)

    def disabled(self) -> "SettingDefinitionQuerySet":
        return self.filter(is_enabled=False)

    def by_key(self, key: str) -> "SettingDefinitionQuerySet":
        if not key:
            return self.none()
        return self.filter(key=key)

    def by_keys(self, keys: list[str]) -> "SettingDefinitionQuerySet":
        if not keys:
            return self.none()
        return self.filter(key__in=keys)

    def by_scope(self, scope: str) -> "SettingDefinitionQuerySet":
        return self.filter(scope=scope)

    def platform_scope(self) -> "SettingDefinitionQuerySet":
        return self.by_scope(SettingScope.PLATFORM.value)

    def tenant_scope(self) -> "SettingDefinitionQuerySet":
        return self.by_scope(SettingScope.TENANT.value)

    def by_type(self, setting_type: str) -> "SettingDefinitionQuerySet":
        return self.filter(setting_type=setting_type)

    def strings(self) -> "SettingDefinitionQuerySet":
        return self.by_type(SettingType.STRING.value)

    def integers(self) -> "SettingDefinitionQuerySet":
        return self.by_type(SettingType.INTEGER.value)

    def booleans(self) -> "SettingDefinitionQuerySet":
        return self.by_type(SettingType.BOOLEAN.value)

    def jsons(self) -> "SettingDefinitionQuerySet":
        return self.by_type(SettingType.JSON.value)

    def enums(self) -> "SettingDefinitionQuerySet":
        return self.by_type(SettingType.ENUM.value)

    def secrets(self) -> "SettingDefinitionQuerySet":
        return self.by_type(SettingType.SECRET.value)

    def durations(self) -> "SettingDefinitionQuerySet":
        return self.by_type(SettingType.DURATION.value)

    def crons(self) -> "SettingDefinitionQuerySet":
        return self.by_type(SettingType.CRON.value)

    def secret_type(self) -> "SettingDefinitionQuerySet":
        return self.filter(is_secret=True)

    def non_secret(self) -> "SettingDefinitionQuerySet":
        return self.filter(is_secret=False)

    def requires_restart(self) -> "SettingDefinitionQuerySet":
        return self.filter(requires_restart=True)

    def editable_by(self, role_code: str) -> "SettingDefinitionQuerySet":
        return self.filter(editable_by__contains=[role_code])

    def deprecated(self) -> "SettingDefinitionQuerySet":
        return self.filter(is_deprecated=True)

    def not_deprecated(self) -> "SettingDefinitionQuerySet":
        return self.filter(is_deprecated=False)

    def by_module(self, app_label: str) -> "SettingDefinitionQuerySet":
        if not app_label:
            return self.none()
        return self.filter(module__app_label=app_label)

    def has_default(self) -> "SettingDefinitionQuerySet":
        return self.exclude(default_value__isnull=True)

    def ordered_by_key(self) -> "SettingDefinitionQuerySet":
        return self.order_by("key", "id")

    def ordered_for_display(self) -> "SettingDefinitionQuerySet":
        return self.order_by("scope", "module__app_label", "key", "id")

    def for_tenant_scope(self) -> "SettingDefinitionQuerySet":
        return self.tenant_scope().enabled().not_deprecated()


class PlatformSettingQuerySet(TimestampedQuerySet):
    def by_definition(self, definition_id: int) -> "PlatformSettingQuerySet":
        return self.filter(definition_id=definition_id)

    def by_key(self, key: str) -> "PlatformSettingQuerySet":
        if not key:
            return self.none()
        return self.filter(definition__key=key)

    def by_keys(self, keys: list[str]) -> "PlatformSettingQuerySet":
        if not keys:
            return self.none()
        return self.filter(definition__key__in=keys)

    def for_tenant(self, tenant_id: str | None) -> "PlatformSettingQuerySet":
        if tenant_id is None:
            return self.filter(tenant_id__isnull=True)
        return self.filter(tenant_id=tenant_id)

    def platform_only(self) -> "PlatformSettingQuerySet":
        return self.filter(tenant_id__isnull=True)

    def tenant_overrides(self) -> "PlatformSettingQuerySet":
        return self.filter(tenant_id__isnull=False)

    def platform_scope(self) -> "PlatformSettingQuerySet":
        return self.filter(definition__scope=SettingScope.PLATFORM.value)

    def tenant_scope(self) -> "PlatformSettingQuerySet":
        return self.filter(definition__scope=SettingScope.TENANT.value)

    def updated_since(self, moment: Any) -> "PlatformSettingQuerySet":
        return self.filter(updated_at__gte=moment)

    def updated_by(self, actor_id: str) -> "PlatformSettingQuerySet":
        if not actor_id:
            return self.none()
        return self.filter(updated_by=actor_id)

    def latest(self) -> Any:
        return self.order_by("-updated_at", "-id").first()

    def by_value_hash(self, value_hash: str) -> "PlatformSettingQuerySet":
        if not value_hash:
            return self.none()
        return self.filter(value_hash=value_hash)

    def ordered_by_key(self) -> "PlatformSettingQuerySet":
        return self.order_by("definition__key", "id")

    def ordered_newest(self) -> "PlatformSettingQuerySet":
        return self.order_by("-updated_at", "-id")


class FeatureFlagQuerySet(SoftDeleteQuerySet):
    def enabled(self) -> "FeatureFlagQuerySet":
        return self.filter(is_enabled=True)

    def disabled(self) -> "FeatureFlagQuerySet":
        return self.filter(is_enabled=False)

    def by_key(self, key: str) -> "FeatureFlagQuerySet":
        if not key:
            return self.none()
        return self.filter(key=key)

    def by_keys(self, keys: list[str]) -> "FeatureFlagQuerySet":
        if not keys:
            return self.none()
        return self.filter(key__in=keys)

    def by_rollout(self, rollout: str) -> "FeatureFlagQuerySet":
        return self.filter(rollout=rollout)

    def off_rollout(self) -> "FeatureFlagQuerySet":
        return self.by_rollout(FeatureFlagRollout.OFF.value)

    def on_rollout(self) -> "FeatureFlagQuerySet":
        return self.by_rollout(FeatureFlagRollout.ON.value)

    def allowlist_rollout(self) -> "FeatureFlagQuerySet":
        return self.by_rollout(FeatureFlagRollout.ALLOWLIST.value)

    def percentage_rollout(self) -> "FeatureFlagQuerySet":
        return self.by_rollout(FeatureFlagRollout.PERCENTAGE.value)

    def globally_on(self) -> "FeatureFlagQuerySet":
        return self.enabled().on_rollout()

    def expired(self, moment: Any = None) -> "FeatureFlagQuerySet":
        from django.utils import timezone

        reference = moment or timezone.now()
        return self.filter(expires_at__isnull=False, expires_at__lt=reference)

    def not_expired(self, moment: Any = None) -> "FeatureFlagQuerySet":
        from django.utils import timezone

        reference = moment or timezone.now()
        return self.filter(expires_at__isnull=True) | self.filter(expires_at__gte=reference)

    def expiring_within_days(self, days: int) -> "FeatureFlagQuerySet":
        cutoff = __import__("django.utils.timezone", fromlist=["now"]).now() + __import__("datetime").timedelta(days=days)
        return self.enabled().filter(expires_at__isnull=False, expires_at__lte=cutoff)

    def for_tenant(self, tenant_id: str | None) -> "FeatureFlagQuerySet":
        if tenant_id is None:
            return self.filter(tenant_allowlist__len=0)
        return self.filter(tenant_allowlist__contains=[tenant_id])

    def has_tenant_allowlist(self) -> "FeatureFlagQuerySet":
        return self.exclude(tenant_allowlist=[])

    def ordered_by_key(self) -> "FeatureFlagQuerySet":
        return self.order_by("key", "id")

    def applicable(self, moment: Any = None) -> "FeatureFlagQuerySet":
        from django.utils import timezone

        reference = moment or timezone.now()
        return self.enabled().not_expired(moment=reference)

    def all_on_for_tenant(self, tenant_id: str) -> "FeatureFlagQuerySet":
        from django.db.models import Q

        return self.applicable().filter(Q(rollout=FeatureFlagRollout.ON.value) | Q(rollout=FeatureFlagRollout.ALLOWLIST.value, tenant_allowlist__contains=[tenant_id]) | Q(rollout=FeatureFlagRollout.PERCENTAGE.value))