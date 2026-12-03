from django.conf import settings
from django.db import models
from django.utils.translation import gettext_lazy as _

from apps.common.models.tenant_scoped import TenantScopedModel
from apps.warehouse.constants import ASSIGNMENT_NOTES_MAX_LENGTH, AssignmentRole, AssignmentStatus
from apps.warehouse.managers.assignment import AssignmentManager


class UserWarehouseAssignment(TenantScopedModel):
    warehouse = models.ForeignKey("warehouse.Warehouse", on_delete=models.CASCADE, related_name="assignments")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="warehouse_assignments")
    role = models.CharField(max_length=16, choices=AssignmentRole.choices, default=AssignmentRole.OPERATOR)
    status = models.CharField(max_length=16, choices=AssignmentStatus.choices, default=AssignmentStatus.ACTIVE, db_index=True)
    is_primary = models.BooleanField(default=False)
    notes = models.CharField(max_length=ASSIGNMENT_NOTES_MAX_LENGTH, blank=True, default="")
    assigned_at = models.DateTimeField(null=True, blank=True)
    revoked_at = models.DateTimeField(null=True, blank=True)

    objects = AssignmentManager()

    class Meta:
        db_table = "warehouse_assignment"
        verbose_name = _("User Warehouse Assignment")
        verbose_name_plural = _("User Warehouse Assignments")
        ordering = ["warehouse", "user"]
        constraints = [
            models.UniqueConstraint(fields=["tenant", "warehouse", "user"], condition=models.Q(is_deleted=False, status=AssignmentStatus.ACTIVE), name="uniq_assignment_active_per_user_warehouse"),
            models.UniqueConstraint(fields=["user"], condition=models.Q(is_primary=True, is_deleted=False, status=AssignmentStatus.ACTIVE), name="uniq_primary_assignment_per_user"),
        ]
        indexes = [
            models.Index(fields=["tenant", "user", "status"]),
            models.Index(fields=["tenant", "warehouse", "status"]),
            models.Index(fields=["tenant", "role"]),
        ]

    def __str__(self):
        return f"{self.user_id} @ {self.warehouse_id} ({self.role})"