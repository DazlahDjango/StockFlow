from __future__ import annotations

from functools import wraps
from typing import Any, Callable

from apps.configs.access.actor import ConfigsActor
from apps.configs.access.policies import assert_can_perform_action, is_high_impact, is_mutation
from apps.configs.constants import AuditOutcome, AuditSeverity, AuditSource
from apps.configs.exceptions import PlatformAuditError
from apps.configs.managers.audit import PlatformAuditEventManager
from apps.configs.utils import audit_severity_for_action, generate_correlation_id, now


def _resolve_actor(actor: ConfigsActor | None) -> ConfigsActor:
    return actor if actor is not None else ConfigsActor.system()


def _resolve_source(actor: ConfigsActor, source: str | None) -> str:
    if source:
        return source
    if actor.is_system:
        return AuditSource.SYSTEM.value
    return AuditSource.API.value


def emit_audit_event(*, actor: ConfigsActor | None, action: str, outcome: str = AuditOutcome.SUCCESS.value, severity: str | None = None, source: str | None = None, target_type: str = "", target_id: str = "", correlation_id: str | None = None, parameters: dict[str, Any] | None = None, enforce_permission: bool = True) -> Any:
    resolved_actor = _resolve_actor(actor)
    if enforce_permission:
        assert_can_perform_action(resolved_actor, action)
    resolved_severity = severity or audit_severity_for_action(action)
    resolved_source = _resolve_source(resolved_actor, source)
    resolved_correlation = correlation_id or resolved_actor.correlation_id or generate_correlation_id()
    manager: PlatformAuditEventManager = PlatformAuditEventManager()
    return manager.record_event(actor_id=resolved_actor.actor_id, actor_type=resolved_actor.actor_type, action=action, defaults={"outcome": outcome, "severity": resolved_severity, "source": resolved_source, "target_type": target_type, "target_id": str(target_id), "correlation_id": resolved_correlation, "ip": resolved_actor.ip_address, "user_agent": resolved_actor.user_agent, "parameters": parameters or {}, "occurred_at": now()})


def emit_success(*, actor: ConfigsActor | None, action: str, target_type: str = "", target_id: str = "", correlation_id: str | None = None, parameters: dict[str, Any] | None = None, enforce_permission: bool = True) -> Any:
    return emit_audit_event(actor=actor, action=action, outcome=AuditOutcome.SUCCESS.value, target_type=target_type, target_id=target_id, correlation_id=correlation_id, parameters=parameters, enforce_permission=enforce_permission)


def emit_failure(*, actor: ConfigsActor | None, action: str, target_type: str = "", target_id: str = "", correlation_id: str | None = None, parameters: dict[str, Any] | None = None, enforce_permission: bool = False) -> Any:
    return emit_audit_event(actor=actor, action=action, outcome=AuditOutcome.FAILURE.value, target_type=target_type, target_id=target_id, correlation_id=correlation_id, parameters=parameters, enforce_permission=enforce_permission)


def emit_denied(*, actor: ConfigsActor | None, action: str, target_type: str = "", target_id: str = "", correlation_id: str | None = None, parameters: dict[str, Any] | None = None) -> Any:
    return emit_audit_event(actor=actor, action=action, outcome=AuditOutcome.DENIED.value, severity=AuditSeverity.WARNING.value, target_type=target_type, target_id=target_id, correlation_id=correlation_id, parameters=parameters, enforce_permission=False)


def emit_partial(*, actor: ConfigsActor | None, action: str, target_type: str = "", target_id: str = "", correlation_id: str | None = None, parameters: dict[str, Any] | None = None, enforce_permission: bool = True) -> Any:
    return emit_audit_event(actor=actor, action=action, outcome=AuditOutcome.PARTIAL.value, target_type=target_type, target_id=target_id, correlation_id=correlation_id, parameters=parameters, enforce_permission=enforce_permission)


def audited(*, action: str, target_type: str = "", enforce_permission: bool = True, emit_failure_events: bool = True, source: str | None = None) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    def decorator(func: Callable[..., Any]) -> Callable[..., Any]:
        @wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            actor = kwargs.get("actor")
            correlation_id = kwargs.get("correlation_id") or (actor.correlation_id if actor else None)
            target_id = kwargs.get("target_id") or ""
            parameters = kwargs.get("audit_parameters") or {}
            try:
                result = func(*args, **kwargs)
            except Exception as exc:
                if emit_failure_events:
                    emit_failure(actor=actor, action=action, target_type=target_type, target_id=str(target_id), correlation_id=correlation_id, parameters={**parameters, "error": str(exc)})
                raise
            emit_success(actor=actor, action=action, target_type=target_type, target_id=str(target_id), correlation_id=correlation_id, parameters=parameters, enforce_permission=enforce_permission)
            return result

        return wrapper

    return decorator


def emit_high_impact(*, actor: ConfigsActor | None, action: str, target_type: str = "", target_id: str = "", correlation_id: str | None = None, parameters: dict[str, Any] | None = None) -> Any:
    if not is_high_impact(action):
        raise PlatformAuditError(f"Action '{action}' is not marked high-impact.")
    return emit_success(actor=actor, action=action, target_type=target_type, target_id=target_id, correlation_id=correlation_id, parameters=parameters, enforce_permission=True)


def emit_system_event(*, action: str, target_type: str = "", target_id: str = "", correlation_id: str | None = None, parameters: dict[str, Any] | None = None, outcome: str = AuditOutcome.SUCCESS.value) -> Any:
    actor = ConfigsActor.system(correlation_id=correlation_id or "")
    return emit_audit_event(actor=actor, action=action, outcome=outcome, target_type=target_type, target_id=target_id, correlation_id=correlation_id, parameters=parameters, enforce_permission=False)


def verify_audit_chain(*, actor: ConfigsActor | None = None) -> dict[str, Any]:
    manager: PlatformAuditEventManager = PlatformAuditEventManager()
    result = manager.verify_chain()
    resolved_actor = _resolve_actor(actor)
    emit_audit_event(actor=resolved_actor, action="audit_chain_verified" if result.get("intact") else "audit_chain_broken", outcome=AuditOutcome.SUCCESS.value if result.get("intact") else AuditOutcome.FAILURE.value, severity=AuditSeverity.NOTICE.value if result.get("intact") else AuditSeverity.CRITICAL.value, parameters=result, enforce_permission=False)
    return result


def audit_decorator_for_mutation(*, action: str, target_type: str = "") -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    def decorator(func: Callable[..., Any]) -> Callable[..., Any]:
        if not is_mutation(action):
            raise PlatformAuditError(f"Action '{action}' is not classified as a mutation.")
        return audited(action=action, target_type=target_type, enforce_permission=True)(func)

    return decorator