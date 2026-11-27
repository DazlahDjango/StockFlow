from django.db import models

from apps.common.models import TenantScopedModel
from apps.inventory.constants import IDEMPOTENCY_KEY_MAX_LENGTH, MOVEMENT_REFERENCE_MAX_LENGTH, ReferenceType
from apps.inventory.managers import MovementReferenceManager
from apps.inventory.validators import validate_idempotency_key, validate_movement_reference


class MovementReference(TenantScopedModel):
    idempotency_key = models.CharField(max_length=IDEMPOTENCY_KEY_MAX_LENGTH, validators=[validate_idempotency_key])
    reference_type = models.CharField(max_length=32, choices=ReferenceType.choices, db_index=True)
    reference_id = models.CharField(max_length=MOVEMENT_REFERENCE_MAX_LENGTH, db_index=True, validators=[validate_movement_reference])
    claimed_at = models.DateTimeField(null=True, blank=True, db_index=True)
    result_summary = models.JSONField(null=True, blank=True)

    objects = MovementReferenceManager()
    all_objects = MovementReferenceManager()

    class Meta:
        verbose_name = "Movement Reference"
        verbose_name_plural = "Movement References"
        constraints = [
            models.UniqueConstraint(fields=["tenant", "idempotency_key"], name="uniq_reference_tenant_idempotency"),
        ]
        indexes = [
            models.Index(fields=["tenant", "reference_type", "reference_id"]),
            models.Index(fields=["tenant", "claimed_at"]),
        ]

    def __str__(self):
        return f"{self.idempotency_key}:{self.reference_type}:{self.reference_id}"