from django.db import models

from apps.common.models import TenantScopedModel
from apps.inventory.constants import MOVEMENT_TYPE_DIRECTION, REASON_CODE_MAX_LENGTH, REASON_LABEL_MAX_LENGTH, MovementType
from apps.inventory.managers import InventoryManager
from apps.inventory.validators import validate_reason_code


class StockMovementReason(TenantScopedModel):
    code = models.CharField(max_length=REASON_CODE_MAX_LENGTH, validators=[validate_reason_code])
    label = models.CharField(max_length=REASON_LABEL_MAX_LENGTH)
    movement_type = models.CharField(max_length=32, choices=MovementType.choices)
    is_system = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True, db_index=True)

    objects = InventoryManager()
    all_objects = InventoryManager()

    class Meta:
        verbose_name = "Stock Movement Reason"
        verbose_name_plural = "Stock Movement Reasons"
        constraints = [
            models.UniqueConstraint(fields=["tenant", "code"], name="uniq_reason_tenant_code"),
        ]
        indexes = [
            models.Index(fields=["tenant", "movement_type", "is_active"]),
        ]

    def __str__(self):
        return f"{self.code}:{self.label}"

    def clean(self):
        from django.core.exceptions import ValidationError
        if self.movement_type not in MOVEMENT_TYPE_DIRECTION:
            raise ValidationError({"movement_type": "Unknown movement type."})