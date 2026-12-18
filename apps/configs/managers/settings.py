from __future__ import annotations

from typing import Any

from apps.configs.managers.base import SoftDeleteDomainManagerBase, TimestampedManagerBase
from apps.configs.querysets.settings import FeatureFlagQuerySet, PlatformSettingQuerySet, SettingDefinitionQuerySet


class SettingDefinitionManager(SoftDeleteDomainManagerBase):
    def get_queryset(self) -> SettingDefinitionQuerySet:
        return SettingDefinitionQuerySet(self.model, using=self._db)

    def enabled(self) -> SettingDefinitionQuerySet:
        return self.get_queryset().enabled()

    def disabled(self) -> SettingDefinitionQuerySet:
        return self.get_queryset().disabled()

    def by_key(self, key: str) -> SettingDefinitionQuerySet:
        return self.get_queryset().by_key(key)

    def by_keys(self, keys: list[str]) -> SettingDefinitionQuerySet:
        return self.get_queryset().by_keys(keys)

    def by_scope(self, scope: str) -> SettingDefinitionQuerySet:
        return self.get_queryset().by_scope(scope)

    def platform_scope(self) -> SettingDefinitionQuerySet:
        return self.get_queryset().platform_scope()

    def tenant_scope(self) -> SettingDefinitionQuerySet:
        return self.get_queryset().tenant_scope()

    def by_type(self, setting_type: str) -> SettingDefinitionQuerySet:
        return self.get_queryset().by_type(setting_type)

    def strings(self) -> SettingDefinitionQuerySet:
        return self.get_queryset().strings()

    def integers(self) -> SettingDefinitionQuerySet:
        return self.get_queryset().integers()

    def booleans(self) -> SettingDefinitionQuerySet:
        return self.get_queryset().booleans()

    def jsons(self) -> SettingDefinitionQuerySet:
        return self.get_queryset().jsons()

    def enums(self) -> SettingDefinitionQuerySet:
        return self.get_queryset().enums()

    def secrets(self) -> SettingDefinitionQuerySet:
        return self.get_queryset().secrets()

    def durations(self) -> SettingDefinitionQuerySet:
        return self.get_queryset().durations()

    def crons(self) -> SettingDefinitionQuerySet:
        return self.get_queryset().crons()

    def secret_type(self) -> SettingDefinitionQuerySet:
        return self.get_queryset().secret_type()

    def non_secret(self) -> SettingDefinitionQuerySet:
        return self.get_queryset().non_secret()

    def requires_restart(self) -> SettingDefinitionQuerySet:
        return self.get_queryset().requires_restart()

    def editable_by(self, role_code: str) -> SettingDefinitionQuerySet:
        return self.get_queryset().editable_by(role_code)

    def deprecated(self) -> SettingDefinitionQuerySet:
        return self.get_queryset().deprecated()

    def not_deprecated(self) -> SettingDefinitionQuerySet:
        return self.get_queryset().not_deprecated()

    def by_module(self, app_label: str) -> SettingDefinitionQuerySet:
        return self.get_queryset().by_module(app_label)

    def has_default(self) -> SettingDefinitionQuerySet:
        return self.get_queryset().has_default()

    def ordered_by_key(self) -> SettingDefinitionQuerySet:
        return self.get_queryset().ordered_by_key()

    def ordered_for_display(self) -> SettingDefinitionQuerySet:
        return self.get_queryset().ordered_for_display()

    def for_tenant_scope(self) -> SettingDefinitionQuerySet:
        return self.get_queryset().for_tenant_scope()

    def get_by_key(self, key: str) -> Any:
        return self.alive().by_key(key).first()

    def require_by_key(self, key: str) -> Any:
        definition = self.get_by_key(key)
        if definition is None:
            raise self.model.DoesNotExist(f"SettingDefinition '{key}' does not exist.")
        return definition

    def upsert_definition(self, *, key: str, defaults: dict[str, Any]) -> tuple[Any, bool]:
        return self.update_or_create(key=key, defaults=defaults)

    def deprecate(self, key: str) -> int:
        return self.by_key(key).update(is_deprecated=True)

    def undeprecate(self, key: str) -> int:
        return self.by_key(key).update(is_deprecated=False)

    def mark_requires_restart(self, key: str) -> int:
        return self.by_key(key).update(requires_restart=True)

    def definitions_for_scope(self, scope: str) -> list[Any]:
        return list(self.alive().by_scope(scope).enabled().not_deprecated().ordered_by_key())


class PlatformSettingManager(TimestampedManagerBase):
    def get_queryset(self) -> PlatformSettingQuerySet:
        return PlatformSettingQuerySet(self.model, using=self._db)

    def by_definition(self, definition_id: int) -> PlatformSettingQuerySet:
        return self.get_queryset().by_definition(definition_id)

    def by_key(self, key: str) -> PlatformSettingQuerySet:
        return self.get_queryset().by_key(key)

    def by_keys(self, keys: list[str]) -> PlatformSettingQuerySet:
        return self.get_queryset().by_keys(keys)

    def for_tenant(self, tenant_id: str | None) -> PlatformSettingQuerySet:
        return self.get_queryset().for_tenant(tenant_id)

    def platform_only(self) -> PlatformSettingQuerySet:
        return self.get_queryset().platform_only()

    def tenant_overrides(self) -> PlatformSettingQuerySet:
        return self.get_queryset().tenant_overrides()

    def platform_scope(self) -> PlatformSettingQuerySet:
        return self.get_queryset().platform_scope()

    def tenant_scope(self) -> PlatformSettingQuerySet:
        return self.get_queryset().tenant_scope()

    def updated_since(self, moment: Any) -> PlatformSettingQuerySet:
        return self.get_queryset().updated_since(moment)

    def updated_by(self, actor_id: str) -> PlatformSettingQuerySet:
        return self.get_queryset().updated_by(actor_id)

    def latest(self) -> Any:
        return self.get_queryset().latest()

    def by_value_hash(self, value_hash: str) -> PlatformSettingQuerySet:
        return self.get_queryset().by_value_hash(value_hash)

    def ordered_by_key(self) -> PlatformSettingQuerySet:
        return self.get_queryset().ordered_by_key()

    def ordered_newest(self) -> PlatformSettingQuerySet:
        return self.get_queryset().ordered_newest()

    def get_for_key(self, key: str, tenant_id: str | None = None) -> Any:
        return self.by_key(key).for_tenant(tenant_id).order_by("-updated_at", "-id").first()

    def set_value(self, *, key: str, tenant_id: str | None, value: Any, value_hash: str, actor_id: str, defaults: dict[str, Any] | None = None) -> Any:
        from apps.configs.constants import SettingSource
        from django.utils import timezone

        definition = self.model._meta.get_field("definition").related_model._default_manager.get(key=key)
        payload = {"value": value, "value_hash": value_hash, "updated_by": actor_id, "updated_at": timezone.now(), "source": SettingSource.PLATFORM.value if tenant_id is None else SettingSource.TENANT.value}
        if defaults:
            payload.update(defaults)
        instance, _ = self.update_or_create(definition=definition, tenant_id=tenant_id, defaults=payload)
        return instance

    def delete_for_key(self, key: str, tenant_id: str | None = None) -> int:
        return self.by_key(key).for_tenant(tenant_id).delete()[0]

    def resolve_effective(self, key: str, tenant_id: str | None = None) -> dict[str, Any]:
        definition = self.model._meta.get_field("definition").related_model._default_manager.get_by_key(key)
        if definition is None:
            return {"key": key, "source": "missing", "value": None}
        if tenant_id is not None:
            tenant_setting = self.by_key(key).for_tenant(tenant_id).order_by("-updated_at", "-id").first()
            if tenant_setting is not None:
                return {"key": key, "source": "tenant", "value": tenant_setting.value}
        platform_setting = self.by_key(key).platform_only().order_by("-updated_at", "-id").first()
        if platform_setting is not None:
            return {"key": key, "source": "platform", "value": platform_setting.value}
        return {"key": key, "source": "code_default", "value": definition.default_value}

    def bulk_set(self, entries: list[dict[str, Any]]) -> list[Any]:
        results: list[Any] = []
        for entry in entries:
            results.append(self.set_value(**entry))
        return results

    def all_effective_for_tenant(self, tenant_id: str | None = None) -> dict[str, dict[str, Any]]:
        definition_manager = self.model._meta.get_field("definition").related_model._default_manager
        keys = list(definition_manager.alive().enabled().not_deprecated().values_list("key", flat=True))
        return {key: self.resolve_effective(key, tenant_id=tenant_id) for key in keys}

    def keys_modified_since(self, moment: Any) -> list[str]:
        return list(self.updated_since(moment).values_list("definition__key", flat=True).distinct())


class FeatureFlagManager(SoftDeleteDomainManagerBase):
    def get_queryset(self) -> FeatureFlagQuerySet:
        return FeatureFlagQuerySet(self.model, using=self._db)

    def enabled(self) -> FeatureFlagQuerySet:
        return self.get_queryset().enabled()

    def disabled(self) -> FeatureFlagQuerySet:
        return self.get_queryset().disabled()

    def by_key(self, key: str) -> FeatureFlagQuerySet:
        return self.get_queryset().by_key(key)

    def by_keys(self, keys: list[str]) -> FeatureFlagQuerySet:
        return self.get_queryset().by_keys(keys)

    def by_rollout(self, rollout: str) -> FeatureFlagQuerySet:
        return self.get_queryset().by_rollout(rollout)

    def off_rollout(self) -> FeatureFlagQuerySet:
        return self.get_queryset().off_rollout()

    def on_rollout(self) -> FeatureFlagQuerySet:
        return self.get_queryset().on_rollout()

    def allowlist_rollout(self) -> FeatureFlagQuerySet:
        return self.get_queryset().allowlist_rollout()

    def percentage_rollout(self) -> FeatureFlagQuerySet:
        return self.get_queryset().percentage_rollout()

    def globally_on(self) -> FeatureFlagQuerySet:
        return self.get_queryset().globally_on()

    def expired(self, moment: Any = None) -> FeatureFlagQuerySet:
        return self.get_queryset().expired(moment=moment)

    def not_expired(self, moment: Any = None) -> FeatureFlagQuerySet:
        return self.get_queryset().not_expired(moment=moment)

    def expiring_within_days(self, days: int) -> FeatureFlagQuerySet:
        return self.get_queryset().expiring_within_days(days)

    def for_tenant(self, tenant_id: str | None) -> FeatureFlagQuerySet:
        return self.get_queryset().for_tenant(tenant_id)

    def has_tenant_allowlist(self) -> FeatureFlagQuerySet:
        return self.get_queryset().has_tenant_allowlist()

    def ordered_by_key(self) -> FeatureFlagQuerySet:
        return self.get_queryset().ordered_by_key()

    def applicable(self, moment: Any = None) -> FeatureFlagQuerySet:
        return self.get_queryset().applicable(moment=moment)

    def all_on_for_tenant(self, tenant_id: str) -> FeatureFlagQuerySet:
        return self.get_queryset().all_on_for_tenant(tenant_id)

    def get_by_key(self, key: str) -> Any:
        return self.alive().by_key(key).first()

    def require_by_key(self, key: str) -> Any:
        flag = self.get_by_key(key)
        if flag is None:
            raise self.model.DoesNotExist(f"FeatureFlag '{key}' does not exist.")
        return flag

    def upsert_flag(self, *, key: str, defaults: dict[str, Any]) -> tuple[Any, bool]:
        return self.update_or_create(key=key, defaults=defaults)

    def is_enabled(self, key: str, *, tenant_id: str | None = None, user_id: str | None = None, moment: Any = None) -> bool:
        flag = self.applicable(moment=moment).by_key(key).first()
        if flag is None:
            return False
        if flag.rollout == "on":
            return True
        if flag.rollout == "off":
            return False
        if flag.rollout == "allowlist":
            if tenant_id and tenant_id in (flag.tenant_allowlist or []):
                return True
            if user_id and user_id in (flag.user_allowlist or []):
                return True
            return False
        if flag.rollout == "percentage":
            seed = tenant_id or user_id or ""
            if not seed:
                return False
            bucket = int(__import__("hashlib").sha256(seed.encode("utf-8")).hexdigest(), 16) % 100
            return bucket < int(flag.rollout_percentage or 0)
        return False

    def enable(self, key: str) -> int:
        return self.by_key(key).update(is_enabled=True)

    def disable(self, key: str) -> int:
        return self.by_key(key).update(is_enabled=False)

    def set_rollout(self, key: str, *, rollout: str, percentage: int | None = None) -> int:
        payload: dict[str, Any] = {"rollout": rollout}
        if percentage is not None:
            payload["rollout_percentage"] = percentage
        return self.by_key(key).update(**payload)

    def add_tenant_to_allowlist(self, key: str, tenant_id: str) -> int:
        flag = self.require_by_key(key)
        allowlist = list(flag.tenant_allowlist or [])
        if tenant_id not in allowlist:
            allowlist.append(tenant_id)
        return self.filter(id=flag.id).update(tenant_allowlist=allowlist)

    def remove_tenant_from_allowlist(self, key: str, tenant_id: str) -> int:
        flag = self.require_by_key(key)
        allowlist = [entry for entry in (flag.tenant_allowlist or []) if entry != tenant_id]
        return self.filter(id=flag.id).update(tenant_allowlist=allowlist)