import uuid

from django.db import models
from django.db.models import Q

from apps.accounts.constants import UserType
from apps.accounts.managers.role import RoleManager
from apps.common.models.tenant_scoped import TenantScopedModel


class Role(TenantScopedModel):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    code = models.CharField(max_length=64, db_index=True)
    name = models.CharField(max_length=100)
    description = models.TextField(max_length=500, blank=True, default="")
    user_type = models.CharField(max_length=16, choices=UserType.choices, default=UserType.TENANT, db_index=True)
    is_system = models.BooleanField(default=False, db_index=True)
    is_default = models.BooleanField(default=False, db_index=True)
    is_active = models.BooleanField(default=True, db_index=True)
    permissions = models.ManyToManyField("accounts.Permission", through="accounts.RolePermission", related_name="roles", blank=True)
    metadata = models.JSONField(default=dict, blank=True)

    objects = RoleManager()
    all_objects = RoleManager()

    class Meta:
        db_table = "accounts_role"
        verbose_name = "Role"
        verbose_name_plural = "Roles"
        ordering = ["name"]
        constraints = [
            models.UniqueConstraint(fields=["tenant", "code"], condition=Q(is_deleted=False), name="unique_role_code_per_tenant"),
        ]
        indexes = [
            models.Index(fields=["tenant", "code"]),
            models.Index(fields=["tenant", "is_system"]),
            models.Index(fields=["tenant", "is_active"]),
        ]

    def __str__(self):
        return f"{self.tenant_id}:{self.code}"

    @property
    def is_platform_role(self):
        return self.user_type == UserType.PLATFORM

    @property
    def is_platform_definition(self):
        return self.user_type == UserType.PLATFORM