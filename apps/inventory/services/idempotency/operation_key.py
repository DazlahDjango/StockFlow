from dataclasses import dataclass

from django.db import IntegrityError, transaction
from django.utils import timezone

from apps.inventory.exceptions import IdempotencyConflictError, ReferenceAlreadyClaimedError, ReferenceNotFoundError
from apps.inventory.models import MovementReference
from apps.inventory.validators import validate_idempotency_key, validate_movement_reference

__all__ = ["OperationKey", "OperationKeyClaim"]


@dataclass(frozen=True)
class OperationKeyClaim:
    reference: MovementReference
    created: bool

    @property
    def is_replay(self):
        return (not self.created) and self.reference.claimed_at is not None


class OperationKey:
    @staticmethod
    def build(*, reference_type, reference_id, suffix=None):
        base = f"{reference_type}:{reference_id}"
        return f"{base}:{suffix}" if suffix else base

    @classmethod
    def validate(cls, key):
        validate_idempotency_key(key)
        return key

    @classmethod
    @transaction.atomic
    def claim(cls, *, tenant, idempotency_key, reference_type, reference_id, actor=None):
        cls.validate(idempotency_key)
        validate_movement_reference(reference_id)
        try:
            reference, created = MovementReference.objects.for_tenant(tenant).select_for_update().get_or_create(
                tenant=tenant,
                idempotency_key=idempotency_key,
                defaults={"reference_type": reference_type, "reference_id": str(reference_id), "created_by_id": getattr(actor, "user_id", None)},
            )
        except IntegrityError:
            reference = MovementReference.objects.for_tenant(tenant).select_for_update().filter(tenant=tenant, idempotency_key=idempotency_key).first()
            if reference is None:
                raise IdempotencyConflictError(details={"idempotency_key": idempotency_key})
            created = False
        if not created and (reference.reference_type != reference_type or reference.reference_id != str(reference_id)):
            raise ReferenceAlreadyClaimedError(details={"idempotency_key": idempotency_key, "expected_reference": f"{reference_type}:{reference_id}", "claimed_reference": f"{reference.reference_type}:{reference.reference_id}"})
        return OperationKeyClaim(reference=reference, created=created)

    @classmethod
    @transaction.atomic
    def finalize(cls, *, reference, result_summary, actor=None):
        reference.claimed_at = timezone.now()
        reference.result_summary = result_summary
        reference.updated_by_id = getattr(actor, "user_id", None)
        reference.save(update_fields=["claimed_at", "result_summary", "updated_by", "updated_at"])
        return reference

    @classmethod
    def get_claim(cls, *, tenant, idempotency_key):
        reference = MovementReference.objects.for_tenant(tenant).filter(tenant=tenant, idempotency_key=idempotency_key).first()
        if reference is None:
            raise ReferenceNotFoundError(details={"idempotency_key": idempotency_key})
        return reference

    @classmethod
    def is_claimed(cls, *, tenant, idempotency_key):
        return MovementReference.objects.for_tenant(tenant).filter(tenant=tenant, idempotency_key=idempotency_key, claimed_at__isnull=False).exists()

    @classmethod
    @transaction.atomic
    def release(cls, *, reference, actor=None):
        reference.claimed_at = None
        reference.result_summary = None
        reference.updated_by_id = getattr(actor, "user_id", None)
        reference.save(update_fields=["claimed_at", "result_summary", "updated_by", "updated_at"])
        return reference