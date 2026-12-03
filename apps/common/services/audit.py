from django.db import transaction

from apps.common.constants import AuditAction
from apps.common.exceptions import DomainError
from apps.common.models import AuditEvent
from apps.common.services.context import (
    _client_ip_from_request,
    _user_agent_from_request,
    current_actor,
    current_request,
    current_tenant,
)


def _resolve_actor(actor):
    resolved = actor if actor is not None else current_actor()
    if resolved is not None and not hasattr(resolved, "_meta") and hasattr(resolved, "user"):
        return resolved.user
    return resolved


def _resolve_tenant(tenant, *, required):
    resolved = tenant if tenant is not None else current_tenant()
    if required and resolved is None:
        raise DomainError("Tenant is required for this audit event.", details={"reason": "tenant_missing"})
    return resolved


def _serialize_value(value):
    if hasattr(value, "isoformat"):
        return value.isoformat()
    if isinstance(value, (str, int, float, bool, type(None), list, dict)):
        return value
    return str(value)


def _snapshot(instance):
    if instance is None:
        return None
    if isinstance(instance, dict):
        return {key: _serialize_value(value) for key, value in instance.items()}
    return {
        field.attname: _serialize_value(getattr(instance, field.attname, None))
        for field in instance._meta.concrete_fields
    }


def _target_type_of(instance):
    if instance is None:
        return ""
    return f"{instance._meta.app_label}.{instance._meta.model_name}"


def _target_id_of(instance):
    if instance is None:
        return ""
    return str(instance.pk) if instance.pk is not None else ""


def _sanitize_metadata(metadata):
    if metadata is None:
        return None
    if not isinstance(metadata, dict):
        return {"value": str(metadata)}
    cleaned = {}
    for key, value in metadata.items():
        if value is None:
            continue
        if isinstance(value, (str, int, float, bool)):
            cleaned[str(key)] = value
        elif isinstance(value, (list, tuple)):
            cleaned[str(key)] = [str(v) if not isinstance(v, (str, int, float, bool)) else v for v in value]
        elif isinstance(value, dict):
            cleaned[str(key)] = {str(k): str(v) if not isinstance(v, (str, int, float, bool)) else v for k, v in value.items()}
        else:
            cleaned[str(key)] = str(value)
    return cleaned


@transaction.atomic
def record_audit(
    *,
    action,
    target=None,
    target_type=None,
    target_id=None,
    before=None,
    after=None,
    metadata=None,
    actor=None,
    tenant=None,
    tenant_required=None,
    require_target=None,
    request=None,
):
    if action not in AuditAction.values:
        raise DomainError("Unsupported audit action.", details={"action": action})

    resolved_actor = _resolve_actor(actor)
    if require_target is None:
        require_target = target is not None
    if tenant_required is None:
        tenant_required = require_target and resolved_actor is not None
    resolved_tenant = _resolve_tenant(tenant, required=tenant_required)

    resolved_target_type = target_type if target_type is not None else _target_type_of(target)
    resolved_target_id = target_id if target_id is not None else _target_id_of(target)

    if require_target:
        if not resolved_target_type or not resolved_target_id:
            raise DomainError("Audit target type and id are required.", details={"target_type": resolved_target_type, "target_id": resolved_target_id})
    else:
        if (resolved_target_type and not resolved_target_id) or (resolved_target_id and not resolved_target_type):
            raise DomainError("Audit target type and id must be provided together.", details={"target_type": resolved_target_type, "target_id": resolved_target_id})

    resolved_request = request if request is not None else current_request()

    event = AuditEvent.objects.create(
        tenant=resolved_tenant,
        actor=resolved_actor,
        action=action,
        target_type=resolved_target_type or "",
        target_id=resolved_target_id or "",
        before=_snapshot(before) if before is not None else None,
        after=_snapshot(after) if after is not None else None,
        metadata=_sanitize_metadata(metadata),
        actor_ip=_client_ip_from_request(resolved_request),
        user_agent=_user_agent_from_request(resolved_request),
    )
    return event


@transaction.atomic
def record_security_event(*, action, actor=None, tenant=None, metadata=None, request=None, target=None):
    return record_audit(action=action, actor=actor, tenant=tenant, tenant_required=False, require_target=target is not None, target=target, metadata=metadata, request=request)