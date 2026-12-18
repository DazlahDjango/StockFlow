from __future__ import annotations

from typing import Any

from apps.configs.querysets.base import AppendOnlyQuerySet


class PlatformAuditEventQuerySet(AppendOnlyQuerySet):
    def by_actor(self, actor_id: str) -> "PlatformAuditEventQuerySet":
        if not actor_id:
            return self.none()
        return self.filter(actor_id=actor_id)

    def by_actor_type(self, actor_type: str) -> "PlatformAuditEventQuerySet":
        return self.filter(actor_type=actor_type)

    def system_actor(self) -> "PlatformAuditEventQuerySet":
        return self.by_actor_type("system")

    def user_actor(self) -> "PlatformAuditEventQuerySet":
        return self.by_actor_type("user")

    def by_action(self, action: str) -> "PlatformAuditEventQuerySet":
        if not action:
            return self.none()
        return self.filter(action=action)

    def by_actions(self, actions: list[str]) -> "PlatformAuditEventQuerySet":
        if not actions:
            return self.none()
        return self.filter(action__in=actions)

    def by_action_prefix(self, prefix: str) -> "PlatformAuditEventQuerySet":
        if not prefix:
            return self.none()
        return self.filter(action__startswith=prefix)

    def by_target(self, target_type: str, target_id: str) -> "PlatformAuditEventQuerySet":
        return self.filter(target_type=target_type, target_id=str(target_id))

    def by_target_type(self, target_type: str) -> "PlatformAuditEventQuerySet":
        return self.filter(target_type=target_type)

    def by_target_id(self, target_id: str) -> "PlatformAuditEventQuerySet":
        if not target_id:
            return self.none()
        return self.filter(target_id=str(target_id))

    def by_outcome(self, outcome: str) -> "PlatformAuditEventQuerySet":
        return self.filter(outcome=outcome)

    def succeeded(self) -> "PlatformAuditEventQuerySet":
        return self.by_outcome("success")

    def failed(self) -> "PlatformAuditEventQuerySet":
        return self.by_outcome("failure")

    def denied(self) -> "PlatformAuditEventQuerySet":
        return self.by_outcome("denied")

    def partial(self) -> "PlatformAuditEventQuerySet":
        return self.by_outcome("partial")

    def by_severity(self, severity: str) -> "PlatformAuditEventQuerySet":
        return self.filter(severity=severity)

    def info(self) -> "PlatformAuditEventQuerySet":
        return self.by_severity("info")

    def notice(self) -> "PlatformAuditEventQuerySet":
        return self.by_severity("notice")

    def warning(self) -> "PlatformAuditEventQuerySet":
        return self.by_severity("warning")

    def critical(self) -> "PlatformAuditEventQuerySet":
        return self.by_severity("critical")

    def by_source(self, source: str) -> "PlatformAuditEventQuerySet":
        return self.filter(source=source)

    def api_source(self) -> "PlatformAuditEventQuerySet":
        return self.by_source("api")

    def cli_source(self) -> "PlatformAuditEventQuerySet":
        return self.by_source("cli")

    def scheduled_source(self) -> "PlatformAuditEventQuerySet":
        return self.by_source("scheduled")

    def task_source(self) -> "PlatformAuditEventQuerySet":
        return self.by_source("task")

    def system_source(self) -> "PlatformAuditEventQuerySet":
        return self.by_source("system")

    def for_correlation(self, correlation_id: str) -> "PlatformAuditEventQuerySet":
        if not correlation_id:
            return self.none()
        return self.filter(correlation_id=correlation_id)

    def occurred_between(self, start: Any, end: Any) -> "PlatformAuditEventQuerySet":
        return self.filter(occurred_at__gte=start, occurred_at__lte=end)

    def occurred_since(self, moment: Any) -> "PlatformAuditEventQuerySet":
        return self.filter(occurred_at__gte=moment)

    def occurred_before(self, moment: Any) -> "PlatformAuditEventQuerySet":
        return self.filter(occurred_at__lt=moment)

    def with_ip(self) -> "PlatformAuditEventQuerySet":
        return self.exclude(ip="")

    def by_ip(self, ip: str) -> "PlatformAuditEventQuerySet":
        if not ip:
            return self.none()
        return self.filter(ip=ip)

    def ordered_chain(self) -> "PlatformAuditEventQuerySet":
        return self.order_by("sequence", "id")

    def ordered_newest(self) -> "PlatformAuditEventQuerySet":
        return self.order_by("-sequence", "-id")

    def latest(self) -> Any:
        return self.order_by("-sequence", "-id").first()

    def latest_for_action(self, action: str) -> Any:
        return self.by_action(action).order_by("-sequence", "-id").first()

    def latest_for_target(self, target_type: str, target_id: str) -> Any:
        return self.by_target(target_type, target_id).order_by("-sequence", "-id").first()

    def by_sequence_range(self, start: int, end: int) -> "PlatformAuditEventQuerySet":
        return self.filter(sequence__gte=start, sequence__lte=end)

    def after_sequence(self, sequence: int) -> "PlatformAuditEventQuerySet":
        return self.filter(sequence__gt=sequence)

    def hash_chain_window(self, *, start_sequence: int, end_sequence: int) -> "PlatformAuditEventQuerySet":
        return self.filter(sequence__gte=start_sequence, sequence__lte=end_sequence).ordered_chain()

    def prune_before(self, cutoff: Any) -> None:
        raise PermissionError("Append-only queryset does not permit pruning via queryset.")

    def count_by_action(self) -> dict[str, int]:
        from django.db.models import Count

        return dict(self.values_list("action").annotate(total=Count("id")))

    def count_by_severity(self) -> dict[str, int]:
        from django.db.models import Count

        return dict(self.values_list("severity").annotate(total=Count("id")))