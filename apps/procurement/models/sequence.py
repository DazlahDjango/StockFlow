from django.db import models

from apps.common.models.tenant_scoped import TenantScopedModel
from apps.procurement.constants import SequenceResetPolicy, SequenceScope
from apps.procurement.managers.sequence import SequenceManager
from apps.procurement.validators import validate_sequence_padding, validate_sequence_prefix, validate_sequence_step


class Sequence(TenantScopedModel):
    scope = models.CharField(max_length=32, choices=SequenceScope.choices, db_index=True)
    name = models.CharField(max_length=64, db_index=True)
    prefix = models.CharField(max_length=16, validators=[validate_sequence_prefix])
    padding = models.PositiveSmallIntegerField(default=6, validators=[validate_sequence_padding])
    step = models.PositiveIntegerField(default=1, validators=[validate_sequence_step])
    next_value = models.PositiveBigIntegerField(default=1)
    reset_policy = models.CharField(max_length=16, choices=SequenceResetPolicy.choices, default=SequenceResetPolicy.NEVER)
    last_reset_at = models.DateTimeField(null=True, blank=True)
    is_active = models.BooleanField(default=True, db_index=True)
    metadata = models.JSONField(null=True, blank=True)

    objects = SequenceManager()

    class Meta:
        db_table = "procurement_sequence"
        ordering = ["scope", "name"]
        constraints = [
            models.UniqueConstraint(fields=["tenant", "scope", "name"], condition=models.Q(is_deleted=False), name="uniq_procurement_sequence_scope_name_per_tenant"),
            models.UniqueConstraint(fields=["tenant", "scope", "prefix"], condition=models.Q(is_deleted=False), name="uniq_procurement_sequence_scope_prefix_per_tenant"),
        ]
        indexes = [
            models.Index(fields=["tenant", "scope", "is_active"]),
            models.Index(fields=["tenant", "scope", "name"]),
            models.Index(fields=["tenant", "prefix"]),
        ]

    def __str__(self):
        return f"{self.scope}:{self.name}"