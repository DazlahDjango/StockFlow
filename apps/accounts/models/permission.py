import uuid

from django.db import models
from django.db.models import Q

from apps.accounts.managers.permission import PermissionManager, AllObjectsPermissionManager
from apps.common.models.soft_delete import SoftDeleteModel
from apps.common.models.timestamped import TimeStampedModel


class Permission(TimeStampedModel, SoftDeleteModel):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    tenant = models.ForeignKey("tenants.Tenant", null=True, blank=True, on_delete=models.PROTECT, related_name="+", db_index=True)
    code = models.CharField(max_length=128, db_index=True)
    name = models.CharField(max_length=150)
    description = models.TextField(max_length=500, blank=True, default="")
    resource = models.CharField(max_length=64, db_index=True)
    action = models.CharField(max_length=32, db_index=True)
    is_system = models.BooleanField(default=False, db_index=True)
    is_active = models.BooleanField(default=True, db_index=True)
    metadata = models.JSONField(default=dict, blank=True)

    objects = PermissionManager()
    all_objects = AllObjectsPermissionManager()

    class Meta:
        db_table = "accounts_permission"
        verbose_name = "Permission"
        verbose_name_plural = "Permissions"
        ordering = ["resource", "action"]
        constraints = [
            models.UniqueConstraint(fields=["tenant", "code"], condition=Q(is_deleted=False, tenant__isnull=False), name="unique_custom_permission_code_per_tenant"),
            models.UniqueConstraint(fields=["code"], condition=Q(is_deleted=False, tenant__isnull=True), name="unique_system_permission_code"),
            models.CheckConstraint(condition=(Q(is_system=True, tenant__isnull=True) | Q(is_system=False, tenant__isnull=False)),name="permission_system_xor_tenant",),
        ]
        indexes = [
            models.Index(fields=["tenant", "code"]),
            models.Index(fields=["tenant", "resource", "action"]),
            models.Index(fields=["is_system", "code"]),
        ]

    def __str__(self):
        return f"{self.tenant_id or 'SYSTEM'}:{self.code}"


class RolePermission(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    role = models.ForeignKey("accounts.Role", on_delete=models.CASCADE, related_name="role_permissions")
    permission = models.ForeignKey("accounts.Permission", on_delete=models.CASCADE, related_name="permission_roles")
    granted_at = models.DateTimeField(auto_now_add=True)
    granted_by = models.ForeignKey("accounts.User", null=True, blank=True, on_delete=models.SET_NULL, related_name="+")

    class Meta:
        db_table = "accounts_role_permission"
        verbose_name = "Role Permission"
        verbose_name_plural = "Role Permissions"
        constraints = [
            models.UniqueConstraint(fields=["role", "permission"], name="unique_role_permission"),
        ]
        indexes = [
            models.Index(fields=["role"]),
            models.Index(fields=["permission"]),
        ]

    def __str__(self):
        return f"{self.role_id}:{self.permission_id}"