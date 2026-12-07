from django.db import transaction
from django.utils import timezone

from apps.procurement.constants import ProcurementEvent, SequenceResetPolicy, SequenceScope
from apps.procurement.exceptions import ProcurementSequenceError
from apps.procurement.models import Sequence
from apps.procurement.services.audit import ProcurementAudit


_DEFAULT_PREFIX_BY_SCOPE = {
    SequenceScope.PURCHASE_REQUEST: "PR",
    SequenceScope.PURCHASE_ORDER: "PO",
    SequenceScope.GOODS_RECEIPT: "GR",
}

_DEFAULT_PADDING_BY_SCOPE = {
    SequenceScope.PURCHASE_REQUEST: 6,
    SequenceScope.PURCHASE_ORDER: 6,
    SequenceScope.GOODS_RECEIPT: 6,
}

_DEFAULT_NAME_BY_SCOPE = {
    SequenceScope.PURCHASE_REQUEST: "default_purchase_request",
    SequenceScope.PURCHASE_ORDER: "default_purchase_order",
    SequenceScope.GOODS_RECEIPT: "default_goods_receipt",
}


def _resolve_defaults(scope):
    if scope not in _DEFAULT_PREFIX_BY_SCOPE:
        raise ProcurementSequenceError("Unsupported sequence scope.", details={"scope": scope})
    return {
        "name": _DEFAULT_NAME_BY_SCOPE[scope],
        "prefix": _DEFAULT_PREFIX_BY_SCOPE[scope],
        "padding": _DEFAULT_PADDING_BY_SCOPE[scope],
    }


def _format_number(*, prefix, padding, value):
    return f"{prefix}-{str(value).zfill(padding)}"


def _needs_reset(sequence, now):
    if sequence.last_reset_at is None:
        return True
    if sequence.reset_policy == SequenceResetPolicy.NEVER:
        return False
    if sequence.reset_policy == SequenceResetPolicy.DAILY:
        return sequence.last_reset_at.date() < now.date()
    if sequence.reset_policy == SequenceResetPolicy.MONTHLY:
        return (sequence.last_reset_at.year, sequence.last_reset_at.month) < (now.year, now.month)
    if sequence.reset_policy == SequenceResetPolicy.YEARLY:
        return sequence.last_reset_at.year < now.year
    return False


@transaction.atomic
def issue_sequence_number(*, tenant, scope, actor=None, name=None, request=None):
    if tenant is None:
        raise ProcurementSequenceError("Tenant is required to issue a sequence number.")
    defaults = _resolve_defaults(scope)
    resolved_name = name or defaults["name"]

    sequence = Sequence.objects.for_update().filter(tenant=tenant, scope=scope, name=resolved_name, is_deleted=False).first()
    if sequence is None:
        sequence = Sequence.objects.create(
            tenant=tenant,
            scope=scope,
            name=resolved_name,
            prefix=defaults["prefix"],
            padding=defaults["padding"],
            step=1,
            next_value=1,
            reset_policy=SequenceResetPolicy.NEVER,
            is_active=True,
            created_by=actor.user if actor else None,
            updated_by=actor.user if actor else None,
        )
        sequence = Sequence.objects.for_update().get(pk=sequence.pk)

    if not sequence.is_active:
        raise ProcurementSequenceError("Sequence is disabled.", details={"scope": scope, "name": resolved_name})

    now = timezone.now()
    if _needs_reset(sequence, now):
        sequence.next_value = 1
        sequence.last_reset_at = now
        sequence.save(update_fields=["next_value", "last_reset_at", "updated_at"])
        if actor is not None:
            ProcurementAudit.record_sequence(
                sequence=sequence,
                actor=actor,
                tenant=tenant,
                event_code=ProcurementEvent.SEQUENCE_RESET,
                metadata={"scope": scope, "name": resolved_name},
                request=request,
            )

    current_value = sequence.next_value
    sequence.next_value = current_value + max(sequence.step, 1)
    sequence.updated_by = actor.user if actor else sequence.updated_by
    sequence.save(update_fields=["next_value", "updated_by", "updated_at"])

    reference = _format_number(prefix=sequence.prefix, padding=sequence.padding, value=current_value)

    if actor is not None:
        ProcurementAudit.record_sequence(
            sequence=sequence,
            actor=actor,
            tenant=tenant,
            event_code=ProcurementEvent.SEQUENCE_ISSUED,
            metadata={"scope": scope, "name": resolved_name, "value": current_value, "reference": reference},
            request=request,
        )
    return reference


def peek_sequence_number(*, tenant, scope, name=None):
    if tenant is None:
        raise ProcurementSequenceError("Tenant is required to peek a sequence number.")
    defaults = _resolve_defaults(scope)
    resolved_name = name or defaults["name"]
    sequence = Sequence.objects.filter(tenant=tenant, scope=scope, name=resolved_name, is_deleted=False).first()
    if sequence is None:
        return _format_number(prefix=defaults["prefix"], padding=defaults["padding"], value=1)
    return _format_number(prefix=sequence.prefix, padding=sequence.padding, value=sequence.next_value)


@transaction.atomic
def reset_sequence(*, actor, tenant, sequence, request=None):
    sequence = Sequence.objects.for_update().get(pk=sequence.pk)
    sequence.next_value = 1
    sequence.last_reset_at = timezone.now()
    sequence.updated_by = actor.user
    sequence.save(update_fields=["next_value", "last_reset_at", "updated_by", "updated_at"])
    ProcurementAudit.record_sequence(
        sequence=sequence,
        actor=actor,
        tenant=tenant,
        event_code=ProcurementEvent.SEQUENCE_RESET,
        metadata={"scope": sequence.scope, "name": sequence.name},
        request=request,
    )
    return sequence


@transaction.atomic
def set_sequence_active(*, actor, tenant, sequence, is_active, request=None):
    sequence = Sequence.objects.for_update().get(pk=sequence.pk)
    sequence.is_active = bool(is_active)
    sequence.updated_by = actor.user
    sequence.save(update_fields=["is_active", "updated_by", "updated_at"])
    event = ProcurementEvent.SEQUENCE_ENABLED if sequence.is_active else ProcurementEvent.SEQUENCE_DISABLED
    ProcurementAudit.record_sequence(
        sequence=sequence,
        actor=actor,
        tenant=tenant,
        event_code=event,
        metadata={"scope": sequence.scope, "name": sequence.name},
        request=request,
    )
    return sequence