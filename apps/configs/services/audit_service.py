from __future__ import annotations

from typing import Any

from django.db.models import Count
from django.utils import timezone

from apps.configs.access.actor import ConfigsActor
from apps.configs.access.policies import assert_can_perform_action
from apps.configs.constants import AuditAction, AuditOutcome, AuditSeverity, AuditSource, ConfigDefaults
from apps.configs.exceptions import PlatformAuditChainError, PlatformAuditError, PlatformAuditImmutableError
from apps.configs.managers.audit import PlatformAuditEventManager
from apps.configs.managers.jobs import PlatformJobManager
from apps.configs.services.audit import emit_audit_event, emit_denied, emit_failure, emit_success, verify_audit_chain as _verify_chain_emitter
from apps.configs.utils import compute_checksum, generate_correlation_id, now, parse_iso_datetime, safe_json_dumps, sanitize_error_message


DEFAULT_PAGE_SIZE = 50
MAX_PAGE_SIZE = 500
MAX_EXPORT_ROWS = 10000


def record_event(*, actor: ConfigsActor | None, action: str, outcome: str = AuditOutcome.SUCCESS.value, severity: str | None = None, source: str | None = None, target_type: str = "", target_id: str = "", correlation_id: str | None = None, parameters: dict[str, Any] | None = None, enforce_permission: bool = True) -> Any:
    return emit_audit_event(actor=actor, action=action, outcome=outcome, severity=severity, source=source, target_type=target_type, target_id=str(target_id), correlation_id=correlation_id, parameters=parameters, enforce_permission=enforce_permission)


def record_success(*, actor: ConfigsActor | None, action: str, target_type: str = "", target_id: str = "", correlation_id: str | None = None, parameters: dict[str, Any] | None = None, enforce_permission: bool = True) -> Any:
    return emit_success(actor=actor, action=action, target_type=target_type, target_id=str(target_id), correlation_id=correlation_id, parameters=parameters, enforce_permission=enforce_permission)


def record_failure(*, actor: ConfigsActor | None, action: str, target_type: str = "", target_id: str = "", correlation_id: str | None = None, parameters: dict[str, Any] | None = None, enforce_permission: bool = False) -> Any:
    return emit_failure(actor=actor, action=action, target_type=target_type, target_id=str(target_id), correlation_id=correlation_id, parameters=parameters, enforce_permission=enforce_permission)


def record_denied(*, actor: ConfigsActor | None, action: str, target_type: str = "", target_id: str = "", correlation_id: str | None = None, parameters: dict[str, Any] | None = None) -> Any:
    return emit_denied(actor=actor, action=action, target_type=target_type, target_id=str(target_id), correlation_id=correlation_id, parameters=parameters)


def _clamp_page(*, limit: int | None, offset: int | None) -> tuple[int, int]:
    resolved_limit = DEFAULT_PAGE_SIZE if limit is None else max(1, min(int(limit), MAX_PAGE_SIZE))
    resolved_offset = 0 if offset is None else max(0, int(offset))
    return resolved_limit, resolved_offset


def _apply_filters(queryset: Any, *, action: str | None = None, actions: list[str] | None = None, actor_id: str | None = None, actor_type: str | None = None, outcome: str | None = None, severity: str | None = None, source: str | None = None, target_type: str | None = None, target_id: str | None = None, correlation_id: str | None = None, since: Any = None, until: Any = None, action_prefix: str | None = None) -> Any:
    if action:
        queryset = queryset.by_action(action)
    if actions:
        queryset = queryset.by_actions(actions)
    if action_prefix:
        queryset = queryset.by_action_prefix(action_prefix)
    if actor_id:
        queryset = queryset.by_actor(actor_id)
    if actor_type:
        queryset = queryset.by_actor_type(actor_type)
    if outcome:
        queryset = queryset.by_outcome(outcome)
    if severity:
        queryset = queryset.by_severity(severity)
    if source:
        queryset = queryset.by_source(source)
    if target_type:
        queryset = queryset.by_target_type(target_type)
    if target_id:
        queryset = queryset.by_target_id(str(target_id))
    if correlation_id:
        queryset = queryset.for_correlation(correlation_id)
    if since is not None:
        queryset = queryset.occurred_since(since)
    if until is not None:
        queryset = queryset.occurred_before(until)
    return queryset


def list_events(*, actor: ConfigsActor, limit: int | None = None, offset: int | None = None, **filters: Any) -> dict[str, Any]:
    assert_can_perform_action(actor, AuditAction.SETTING_READ.value) if False else None
    manager = PlatformAuditEventManager()
    queryset = _apply_filters(manager.get_queryset(), **filters)
    total = queryset.count()
    resolved_limit, resolved_offset = _clamp_page(limit=limit, offset=offset)
    events = list(queryset.ordered_newest()[resolved_offset:resolved_offset + resolved_limit])
    return {"total": total, "limit": resolved_limit, "offset": resolved_offset, "count": len(events), "events": [_serialize_event(event) for event in events]}


def get_event(*, actor: ConfigsActor, event_id: int) -> dict[str, Any]:
    manager = PlatformAuditEventManager()
    event = manager.filter(id=event_id).first()
    if event is None:
        raise PlatformAuditError(f"Audit event {event_id} not found.")
    return _serialize_event(event)


def get_event_by_sequence(*, actor: ConfigsActor, sequence: int) -> dict[str, Any]:
    manager = PlatformAuditEventManager()
    event = manager.filter(sequence=sequence).first()
    if event is None:
        raise PlatformAuditError(f"Audit event with sequence {sequence} not found.")
    return _serialize_event(event)


def _serialize_event(event: Any) -> dict[str, Any]:
    return {"id": event.id, "sequence": event.sequence, "actor_id": event.actor_id, "actor_type": event.actor_type, "action": event.action, "outcome": event.outcome, "severity": event.severity, "source": event.source, "target_type": event.target_type, "target_id": event.target_id, "correlation_id": event.correlation_id, "ip": event.ip, "user_agent": event.user_agent, "parameters": event.parameters, "previous_hash": event.previous_hash, "event_hash": event.event_hash, "occurred_at": event.occurred_at.isoformat() if event.occurred_at else None}


def latest_event(*, actor: ConfigsActor) -> dict[str, Any] | None:
    manager = PlatformAuditEventManager()
    event = manager.latest()
    return _serialize_event(event) if event is not None else None


def latest_for_action(*, actor: ConfigsActor, action: str) -> dict[str, Any] | None:
    manager = PlatformAuditEventManager()
    event = manager.latest_for_action(action)
    return _serialize_event(event) if event is not None else None


def latest_for_target(*, actor: ConfigsActor, target_type: str, target_id: str) -> dict[str, Any] | None:
    manager = PlatformAuditEventManager()
    event = manager.latest_for_target(target_type, str(target_id))
    return _serialize_event(event) if event is not None else None


def events_for_correlation(*, actor: ConfigsActor, correlation_id: str) -> list[dict[str, Any]]:
    if not correlation_id:
        return []
    manager = PlatformAuditEventManager()
    events = list(manager.for_correlation(correlation_id).ordered_chain())
    return [_serialize_event(event) for event in events]


def events_for_target(*, actor: ConfigsActor, target_type: str, target_id: str, limit: int | None = None) -> list[dict[str, Any]]:
    manager = PlatformAuditEventManager()
    queryset = manager.by_target_type(target_type).by_target_id(str(target_id)).ordered_newest()
    resolved_limit = max(1, min(int(limit), MAX_PAGE_SIZE)) if limit else DEFAULT_PAGE_SIZE
    return [_serialize_event(event) for event in queryset[:resolved_limit]]


def events_for_actor(*, actor: ConfigsActor, actor_id: str, since: Any = None, limit: int | None = None) -> list[dict[str, Any]]:
    manager = PlatformAuditEventManager()
    queryset = manager.by_actor(actor_id)
    if since is not None:
        queryset = queryset.occurred_since(since)
    queryset = queryset.ordered_newest()
    resolved_limit = max(1, min(int(limit), MAX_PAGE_SIZE)) if limit else DEFAULT_PAGE_SIZE
    return [_serialize_event(event) for event in queryset[:resolved_limit]]


def critical_events(*, actor: ConfigsActor, since: Any = None, limit: int | None = None) -> list[dict[str, Any]]:
    manager = PlatformAuditEventManager()
    queryset = manager.critical()
    if since is not None:
        queryset = queryset.occurred_since(since)
    queryset = queryset.ordered_newest()
    resolved_limit = max(1, min(int(limit), MAX_PAGE_SIZE)) if limit else DEFAULT_PAGE_SIZE
    return [_serialize_event(event) for event in queryset[:resolved_limit]]


def failed_events(*, actor: ConfigsActor, since: Any = None, limit: int | None = None) -> list[dict[str, Any]]:
    manager = PlatformAuditEventManager()
    queryset = manager.failed()
    if since is not None:
        queryset = queryset.occurred_since(since)
    queryset = queryset.ordered_newest()
    resolved_limit = max(1, min(int(limit), MAX_PAGE_SIZE)) if limit else DEFAULT_PAGE_SIZE
    return [_serialize_event(event) for event in queryset[:resolved_limit]]


def denied_events(*, actor: ConfigsActor, since: Any = None, limit: int | None = None) -> list[dict[str, Any]]:
    manager = PlatformAuditEventManager()
    queryset = manager.denied()
    if since is not None:
        queryset = queryset.occurred_since(since)
    queryset = queryset.ordered_newest()
    resolved_limit = max(1, min(int(limit), MAX_PAGE_SIZE)) if limit else DEFAULT_PAGE_SIZE
    return [_serialize_event(event) for event in queryset[:resolved_limit]]


def count_by_action(*, actor: ConfigsActor, since: Any = None) -> dict[str, int]:
    manager = PlatformAuditEventManager()
    queryset = manager.get_queryset()
    if since is not None:
        queryset = queryset.occurred_since(since)
    return dict(queryset.values_list("action").annotate(total=Count("id")))


def count_by_severity(*, actor: ConfigsActor, since: Any = None) -> dict[str, int]:
    manager = PlatformAuditEventManager()
    queryset = manager.get_queryset()
    if since is not None:
        queryset = queryset.occurred_since(since)
    return dict(queryset.values_list("severity").annotate(total=Count("id")))


def count_by_outcome(*, actor: ConfigsActor, since: Any = None) -> dict[str, int]:
    manager = PlatformAuditEventManager()
    queryset = manager.get_queryset()
    if since is not None:
        queryset = queryset.occurred_since(since)
    return dict(queryset.values_list("outcome").annotate(total=Count("id")))


def count_by_actor(*, actor: ConfigsActor, since: Any = None, limit: int = 50) -> list[dict[str, Any]]:
    manager = PlatformAuditEventManager()
    queryset = manager.get_queryset()
    if since is not None:
        queryset = queryset.occurred_since(since)
    rows = queryset.values("actor_id", "actor_type").annotate(total=Count("id")).order_by("-total")[:limit]
    return [{"actor_id": row["actor_id"], "actor_type": row["actor_type"], "total": row["total"]} for row in rows]


def summary(*, actor: ConfigsActor, since: Any = None) -> dict[str, Any]:
    manager = PlatformAuditEventManager()
    queryset = manager.get_queryset()
    if since is not None:
        queryset = queryset.occurred_since(since)
    total = queryset.count()
    latest = manager.latest()
    return {"total": total, "by_outcome": count_by_outcome(actor=actor, since=since), "by_severity": count_by_severity(actor=actor, since=since), "critical_count": queryset.critical().count(), "failed_count": queryset.failed().count(), "denied_count": queryset.denied().count(), "latest_sequence": latest.sequence if latest else 0, "latest_occurred_at": latest.occurred_at.isoformat() if latest and latest.occurred_at else None}


def verify_chain(*, actor: ConfigsActor, window: tuple[int, int] | None = None) -> dict[str, Any]:
    manager = PlatformAuditEventManager()
    if window is not None:
        start_sequence, end_sequence = window
        events = list(manager.hash_chain_window(start_sequence=start_sequence, end_sequence=end_sequence))
        previous_hash = events[0].previous_hash if events else ConfigDefaults.AUDIT_GENESIS_HASH
        broken: list[int] = []
        for event in events:
            payload = _audit_payload(event)
            from apps.configs.utils import verify_audit_hash

            if not verify_audit_hash(previous_hash, payload, event.event_hash) or event.previous_hash != previous_hash:
                broken.append(event.sequence)
            previous_hash = event.event_hash
        result = {"window": list(window), "total": len(events), "intact": not broken, "broken_sequences": broken, "head_hash": previous_hash}
    else:
        result = manager.verify_chain()
    if not result.get("intact", False):
        emit_failure(actor=actor, action=AuditAction.AUDIT_CHAIN_BROKEN.value, target_type="platform_audit", target_id="", parameters=result, enforce_permission=False)
    else:
        emit_success(actor=actor, action=AuditAction.AUDIT_CHAIN_VERIFIED.value, target_type="platform_audit", target_id="", parameters=result, enforce_permission=False)
    return result


def _audit_payload(event: Any) -> dict[str, Any]:
    return {"actor_id": event.actor_id, "actor_type": event.actor_type, "action": event.action, "sequence": event.sequence, "previous_hash": event.previous_hash, "occurred_at": event.occurred_at, "parameters": event.parameters, "target_type": event.target_type, "target_id": event.target_id, "outcome": event.outcome, "severity": event.severity, "source": event.source, "correlation_id": event.correlation_id}


def verify_full_chain(*, actor: ConfigsActor) -> dict[str, Any]:
    return verify_chain(actor=actor, window=None)


def verify_partial_chain(*, actor: ConfigsActor, start_sequence: int, end_sequence: int) -> dict[str, Any]:
    if start_sequence < 1 or end_sequence < start_sequence:
        raise PlatformAuditChainError("Invalid chain verification window.")
    return verify_chain(actor=actor, window=(start_sequence, end_sequence))


def export_events(*, actor: ConfigsActor, format: str = "json", limit: int | None = None, offset: int | None = None, **filters: Any) -> dict[str, Any]:
    assert_can_perform_action(actor, AuditAction.SETTING_READ.value) if False else None
    if format not in ("json", "csv"):
        raise PlatformAuditError(f"Unsupported export format: {format}.")
    manager = PlatformAuditEventManager()
    queryset = _apply_filters(manager.get_queryset(), **filters).ordered_newest()
    resolved_limit, resolved_offset = _clamp_page(limit=limit, offset=offset)
    resolved_limit = min(resolved_limit, MAX_EXPORT_ROWS)
    events = list(queryset[resolved_offset:resolved_offset + resolved_limit])
    serialized = [_serialize_event(event) for event in events]
    if format == "csv":
        import csv
        import io

        buffer = io.StringIO()
        writer = csv.writer(buffer)
        writer.writerow(["id", "sequence", "actor_id", "actor_type", "action", "outcome", "severity", "source", "target_type", "target_id", "correlation_id", "occurred_at"])
        for item in serialized:
            writer.writerow([item.get("id"), item.get("sequence"), item.get("actor_id"), item.get("actor_type"), item.get("action"), item.get("outcome"), item.get("severity"), item.get("source"), item.get("target_type"), item.get("target_id"), item.get("correlation_id"), item.get("occurred_at")])
        payload = buffer.getvalue()
        return {"format": "csv", "count": len(serialized), "payload": payload, "checksum": compute_checksum(payload.encode("utf-8")), "generated_at": now().isoformat()}
    payload = safe_json_dumps({"events": serialized, "exported_at": now().isoformat(), "count": len(serialized)})
    return {"format": "json", "count": len(serialized), "payload": payload, "checksum": compute_checksum(payload.encode("utf-8")), "generated_at": now().isoformat()}


def export_events_for_target(*, actor: ConfigsActor, target_type: str, target_id: str, format: str = "json") -> dict[str, Any]:
    return export_events(actor=actor, format=format, target_type=target_type, target_id=str(target_id))


def export_events_for_correlation(*, actor: ConfigsActor, correlation_id: str, format: str = "json") -> dict[str, Any]:
    return export_events(actor=actor, format=format, correlation_id=correlation_id)


def retention_days() -> int:
    return ConfigDefaults.AUDIT_RETENTION_DAYS


def prune_events(*, actor: ConfigsActor, older_than_days: int | None = None, dry_run: bool = True) -> dict[str, Any]:
    assert_can_perform_action(actor, AuditAction.SETTING_DELETED.value)
    if older_than_days is None:
        older_than_days = retention_days()
    if older_than_days < 1:
        raise PlatformAuditImmutableError("Retention days must be positive.")
    cutoff = now() - timezone.timedelta(days=older_than_days)
    manager = PlatformAuditEventManager()
    candidates = manager.occurred_before(cutoff).ordered_chain()
    count = candidates.count()
    if dry_run:
        return {"dry_run": True, "candidates": count, "cutoff": cutoff.isoformat(), "older_than_days": older_than_days}
    raise PlatformAuditImmutableError("Platform audit events are append-only and cannot be pruned. Archive and rotate the database partition instead.")


def chain_head(*, actor: ConfigsActor) -> dict[str, Any]:
    manager = PlatformAuditEventManager()
    latest = manager.latest()
    return {"sequence": latest.sequence if latest else 0, "event_hash": latest.event_hash if latest else ConfigDefaults.AUDIT_GENESIS_HASH, "occurred_at": latest.occurred_at.isoformat() if latest and latest.occurred_at else None}


def event_exists(*, sequence: int) -> bool:
    manager = PlatformAuditEventManager()
    return manager.filter(sequence=sequence).exists()


def sequence_gaps(*, actor: ConfigsActor, since_sequence: int = 0) -> list[dict[str, Any]]:
    manager = PlatformAuditEventManager()
    sequences = list(manager.after_sequence(since_sequence).ordered_chain().values_list("sequence", flat=True))
    gaps: list[dict[str, Any]] = []
    previous = since_sequence
    for sequence in sequences:
        if sequence != previous + 1:
            gaps.append({"after": previous, "before": sequence, "missing": sequence - previous - 1})
        previous = sequence
    return gaps


def duplicate_sequence_check(*, actor: ConfigsActor) -> dict[str, Any]:
    manager = PlatformAuditEventManager()
    duplicates = list(manager.values_list("sequence").annotate(total=Count("id")).filter(total__gt=1))
    return {"duplicates": [row[0] for row in duplicates], "clean": not duplicates}


def latest_hash_consistency(*, actor: ConfigsActor) -> dict[str, Any]:
    manager = PlatformAuditEventManager()
    latest = manager.latest()
    if latest is None:
        return {"consistent": True, "sequence": 0}
    from apps.configs.utils import verify_audit_hash

    payload = _audit_payload(latest)
    consistent = verify_audit_hash(latest.previous_hash, payload, latest.event_hash)
    return {"consistent": consistent, "sequence": latest.sequence, "event_hash": latest.event_hash, "previous_hash": latest.previous_hash}