from django.core.exceptions import ValidationError
from django.db import models

from apps.common.models import TenantScopedModel
from apps.inventory.constants import IDEMPOTENCY_KEY_MAX_LENGTH, MOVEMENT_NOTE_MAX_LENGTH, MOVEMENT_REFERENCE_MAX_LENGTH, QUANTITY_DECIMAL_PLACES, QUANTITY_MAX_DIGITS, MovementDirection, MovementType, ReferenceType
from apps.inventory.managers import StockMovementManager
from apps.inventory.validators import validate_idempotency_key, validate_movement_note, validate_movement_reference, validate_movement_type_direction, validate_positive_quantity


class StockMovement(TenantScopedModel):
    product = models.ForeignKey("catalog.Product", on_delete=models.PROTECT, related_name="stock_movements")
    warehouse = models.ForeignKey("warehouse.Warehouse", on_delete=models.PROTECT, related_name="stock_movements")
    movement_type = models.CharField(max_length=32, choices=MovementType.choices, db_index=True)
    direction = models.CharField(max_length=16, choices=MovementDirection.choices, db_index=True)
    quantity = models.DecimalField(max_digits=QUANTITY_MAX_DIGITS, decimal_places=QUANTITY_DECIMAL_PLACES, validators=[validate_positive_quantity])
    reference_type = models.CharField(max_length=32, choices=ReferenceType.choices, db_index=True)
    reference_id = models.CharField(max_length=MOVEMENT_REFERENCE_MAX_LENGTH, db_index=True, validators=[validate_movement_reference])
    reason = models.ForeignKey("inventory.StockMovementReason", null=True, blank=True, on_delete=models.PROTECT, related_name="movements")
    note = models.CharField(max_length=MOVEMENT_NOTE_MAX_LENGTH, blank=True, default="", validators=[validate_movement_note])
    occurred_at = models.DateTimeField(db_index=True)
    idempotency_key = models.CharField(max_length=IDEMPOTENCY_KEY_MAX_LENGTH, db_index=True, validators=[validate_idempotency_key])

    objects = StockMovementManager()
    all_objects = StockMovementManager()

    class Meta:
        verbose_name = "Stock Movement"
        verbose_name_plural = "Stock Movements"
        ordering = ["-occurred_at", "-id"]
        constraints = [
            models.UniqueConstraint(fields=["tenant", "idempotency_key"], name="uniq_movement_tenant_idempotency"),
            models.CheckConstraint(condition=models.Q(quantity__gt=0), name="movement_quantity_positive"),
        ]
        indexes = [
            models.Index(fields=["tenant", "warehouse", "product", "occurred_at"]),
            models.Index(fields=["tenant", "reference_type", "reference_id"]),
            models.Index(fields=["tenant", "movement_type", "occurred_at"]),
        ]

    def __str__(self):
        return f"{self.movement_type}:{self.product_id}:{self.quantity}"

    def clean(self):
        validate_movement_type_direction(self.movement_type, self.direction)
        if self.reason_id and self.reason.movement_type != self.movement_type:
            raise ValidationError({"reason": "Reason movement type does not match movement type."})
        if self.reason_id and self.reason.tenant_id != self.tenant_id:
            raise ValidationError({"reason": "Reason does not belong to the same tenant."})

    def save(self, *args, **kwargs):
        if self.pk is not None:
            raise ValidationError("Stock movements are immutable once persisted.")
        self.full_clean()
        return super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValidationError("Stock movements cannot be deleted.")