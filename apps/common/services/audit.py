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
    return actor if actor is not None else current_actor()


def _resolve_tenant(tenant, *, required):
    resolved = tenant if tenant is not None else current_tenant()
    if required and resolved is None:
        raise DomainError("Tenant is required for this audit event.", details={"reason": "tenant_missing"})
    return resolved


def _snapshot(instance):
    if instance is None:
        return None
    if isinstance(instance, dict):
        return instance
    snapshot = {}
    for field in instance._meta.concrete_fields:
        value = getattr(instance, field.attname, None)
        if hasattr(value, "isoformat"):
            value = value.isoformat()
        elif hasattr(value, "__str__") and not isinstance(value, (str, int, float, bool, type(None), list, dict)):
            value = str(value)
        snapshot[field.attname] = value
    return snapshot


def _target_type_of(instance):
    if instance is None:
        return ""
    return f"{instance._meta.app_label}.{instance._meta.model_name}"


def _target_id_of(instance):
    if instance is None:
        return ""
    return str(instance.pk) if instance.pk is not None else ""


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
    request=None,
):
    if action not in AuditAction.values:
        raise DomainError("Unsupported audit action.", details={"action": action})

    resolved_actor = _resolve_actor(actor)
    if tenant_required is None:
        tenant_required = target is not None
    resolved_tenant = _resolve_tenant(tenant, required=tenant_required)

    resolved_target_type = target_type if target_type is not None else _target_type_of(target)
    resolved_target_id = target_id if target_id is not None else _target_id_of(target)

    if not resolved_target_type or not resolved_target_id:
        raise DomainError("Audit target type and id are required.", details={"target_type": resolved_target_type, "target_id": resolved_target_id})

    resolved_request = request if request is not None else current_request()

    event = AuditEvent.objects.create(
        tenant=resolved_tenant,
        actor=resolved_actor,
        action=action,
        target_type=resolved_target_type,
        target_id=resolved_target_id,
        before=_snapshot(before) if before is not None else None,
        after=_snapshot(after) if after is not None else None,
        metadata=metadata,
        actor_ip=_client_ip_from_request(resolved_request),
        user_agent=_user_agent_from_request(resolved_request),
    )
    return event