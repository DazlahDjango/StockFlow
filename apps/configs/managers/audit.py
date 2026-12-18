from __future__ import annotations

from typing import Any

from apps.configs.managers.base import AppendOnlyDomainManagerBase
from apps.configs.querysets.audit import PlatformAuditEventQuerySet


class PlatformAuditEventManager(AppendOnlyDomainManagerBase):
    def get_queryset(self) -> PlatformAuditEventQuerySet:
        return PlatformAuditEventQuerySet(self.model, using=self._db)

    def by_actor(self, actor_id: str) -> PlatformAuditEventQuerySet:
        return self.get_queryset().by_actor(actor_id)

    def by_actor_type(self, actor_type: str) -> PlatformAuditEventQuerySet:
        return self.get_queryset().by_actor_type(actor_type)

    def system_actor(self) -> PlatformAuditEventQuerySet:
        return self.get_queryset().system_actor()

    def user_actor(self) -> PlatformAuditEventQuerySet:
        return self.get_queryset().user_actor()

    def by_action(self, action: str) -> PlatformAuditEventQuerySet:
        return self.get_queryset().by_action(action)

    def by_actions(self, actions: list[str]) -> PlatformAuditEventQuerySet:
        return self.get_queryset().by_actions(actions)

    def by_action_prefix(self, prefix: str) -> PlatformAuditEventQuerySet:
        return self.get_queryset().by_action_prefix(prefix)

    def by_target(self, target_type: str, target_id: str) -> PlatformAuditEventQuerySet:
        return self.get_queryset().by_target(target_type, target_id)

    def by_target_type(self, target_type: str) -> PlatformAuditEventQuerySet:
        return self.get_queryset().by_target_type(target_type)

    def by_target_id(self, target_id: str) -> PlatformAuditEventQuerySet:
        return self.get_queryset().by_target_id(target_id)

    def by_outcome(self, outcome: str) -> PlatformAuditEventQuerySet:
        return self.get_queryset().by_outcome(outcome)

    def succeeded(self) -> PlatformAuditEventQuerySet:
        return self.get_queryset().succeeded()

    def failed(self) -> PlatformAuditEventQuerySet:
        return self.get_queryset().failed()

    def denied(self) -> PlatformAuditEventQuerySet:
        return self.get_queryset().denied()

    def partial(self) -> PlatformAuditEventQuerySet:
        return self.get_queryset().partial()

    def by_severity(self, severity: str) -> PlatformAuditEventQuerySet:
        return self.get_queryset().by_severity(severity)

    def info(self) -> PlatformAuditEventQuerySet:
        return self.get_queryset().info()

    def notice(self) -> PlatformAuditEventQuerySet:
        return self.get_queryset().notice()

    def warning(self) -> PlatformAuditEventQuerySet:
        return self.get_queryset().warning()

    def critical(self) -> PlatformAuditEventQuerySet:
        return self.get_queryset().critical()

    def by_source(self, source: str) -> PlatformAuditEventQuerySet:
        return self.get_queryset().by_source(source)

    def api_source(self) -> PlatformAuditEventQuerySet:
        return self.get_queryset().api_source()

    def cli_source(self) -> PlatformAuditEventQuerySet:
        return self.get_queryset().cli_source()

    def scheduled_source(self) -> PlatformAuditEventQuerySet:
        return self.get_queryset().scheduled_source()

    def task_source(self) -> PlatformAuditEventQuerySet:
        return self.get_queryset().task_source()

    def system_source(self) -> PlatformAuditEventQuerySet:
        return self.get_queryset().system_source()

    def for_correlation(self, correlation_id: str) -> PlatformAuditEventQuerySet:
        return self.get_queryset().for_correlation(correlation_id)

    def occurred_between(self, start: Any, end: Any) -> PlatformAuditEventQuerySet:
        return self.get_queryset().occurred_between(start, end)

    def occurred_since(self, moment: Any) -> PlatformAuditEventQuerySet:
        return self.get_queryset().occurred_since(moment)

    def occurred_before(self, moment: Any) -> PlatformAuditEventQuerySet:
        return self.get_queryset().occurred_before(moment)

    def with_ip(self) -> PlatformAuditEventQuerySet:
        return self.get_queryset().with_ip()

    def by_ip(self, ip: str) -> PlatformAuditEventQuerySet:
        return self.get_queryset().by_ip(ip)

    def ordered_chain(self) -> PlatformAuditEventQuerySet:
        return self.get_queryset().ordered_chain()

    def ordered_newest(self) -> PlatformAuditEventQuerySet:
        return self.get_queryset().ordered_newest()

    def latest(self) -> Any:
        return self.get_queryset().latest()

    def latest_for_action(self, action: str) -> Any:
        return self.get_queryset().latest_for_action(action)

    def latest_for_target(self, target_type: str, target_id: str) -> Any:
        return self.get_queryset().latest_for_target(target_type, target_id)

    def by_sequence_range(self, start: int, end: int) -> PlatformAuditEventQuerySet:
        return self.get_queryset().by_sequence_range(start, end)

    def after_sequence(self, sequence: int) -> PlatformAuditEventQuerySet:
        return self.get_queryset().after_sequence(sequence)

    def hash_chain_window(self, *, start_sequence: int, end_sequence: int) -> PlatformAuditEventQuerySet:
        return self.get_queryset().hash_chain_window(start_sequence=start_sequence, end_sequence=end_sequence)

    def count_by_action(self) -> dict[str, int]:
        return self.get_queryset().count_by_action()

    def count_by_severity(self) -> dict[str, int]:
        return self.get_queryset().count_by_severity()

    def record_event(self, *, actor_id: str, actor_type: str, action: str, defaults: dict[str, Any]) -> Any:
        from apps.configs.constants import ConfigDefaults
        from apps.configs.utils import build_audit_hash, now, redact_mapping

        latest = self.latest()
        previous_hash = latest.event_hash if latest is not None else ConfigDefaults.AUDIT_GENESIS_HASH
        next_sequence = (latest.sequence + 1) if latest is not None else 1
        payload = dict(defaults)
        payload.update({"actor_id": actor_id, "actor_type": actor_type, "action": action, "sequence": next_sequence, "previous_hash": previous_hash, "occurred_at": now(), "parameters": redact_mapping(payload.get("parameters") or {})})
        payload["event_hash"] = build_audit_hash(previous_hash, {k: v for k, v in payload.items() if k != "event_hash"})
        return self.create(**payload)

    def verify_chain(self) -> dict[str, Any]:
        from apps.configs.constants import ConfigDefaults
        from apps.configs.utils import verify_audit_hash

        events = list(self.ordered_chain())
        previous_hash = ConfigDefaults.AUDIT_GENESIS_HASH
        broken: list[int] = []
        for event in events:
            payload = {field: getattr(event, field) for field in ("actor_id", "actor_type", "action", "sequence", "previous_hash", "occurred_at", "parameters", "target_type", "target_id", "outcome", "severity", "source", "correlation_id")}
            if not verify_audit_hash(previous_hash, payload, event.event_hash) or event.previous_hash != previous_hash:
                broken.append(event.sequence)
            previous_hash = event.event_hash
        return {"total": len(events), "intact": not broken, "broken_sequences": broken, "head_hash": previous_hash}