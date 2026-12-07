from django.conf import settings
from django.db import models
from django.utils import timezone

from apps.common.models.tenant_scoped import TenantScopedModel
from apps.procurement.constants import ApprovalDecision, ApprovalStatus, ApprovalTargetType
from apps.procurement.managers.approval import ApprovalManager
from apps.procurement.validators import validate_approval_note, validate_approval_step_order


class Approval(TenantScopedModel):
    target_type = models.CharField(max_length=32, choices=ApprovalTargetType.choices, db_index=True)
    target_id = models.CharField(max_length=64, db_index=True)
    step_order = models.PositiveSmallIntegerField(default=1, validators=[validate_approval_step_order])
    status = models.CharField(max_length=16, choices=ApprovalStatus.choices, default=ApprovalStatus.PENDING, db_index=True)
    decision = models.CharField(max_length=16, choices=ApprovalDecision.choices, blank=True, default="")
    required_role = models.CharField(max_length=64, blank=True, default="")
    assigned_to = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    decided_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    note = models.TextField(blank=True, default="", validators=[validate_approval_note])
    due_at = models.DateTimeField(null=True, blank=True)
    decided_at = models.DateTimeField(null=True, blank=True)
    metadata = models.JSONField(null=True, blank=True)

    objects = ApprovalManager()

    class Meta:
        db_table = "procurement_approval"
        ordering = ["target_type", "target_id", "step_order"]
        indexes = [
            models.Index(fields=["tenant", "target_type", "target_id"]),
            models.Index(fields=["tenant", "status"]),
            models.Index(fields=["tenant", "assigned_to", "status"]),
            models.Index(fields=["tenant", "required_role", "status"]),
            models.Index(fields=["tenant", "due_at"]),
        ]
        constraints = [
            models.UniqueConstraint(fields=["tenant", "target_type", "target_id", "step_order"], condition=models.Q(is_deleted=False), name="uniq_procurement_approval_target_step"),
        ]

    def __str__(self):
        return f"{self.target_type}:{self.target_id}:{self.step_order}"

    def decide(self, *, decision, by=None, note="", at=None):
        self.decision = decision
        self.note = note or self.note
        self.decided_by = by
        self.decided_at = at or timezone.now()
        if decision == ApprovalDecision.APPROVE:
            self.status = ApprovalStatus.APPROVED
        elif decision == ApprovalDecision.REJECT:
            self.status = ApprovalStatus.REJECTED
        elif decision == ApprovalDecision.ESCALATE:
            self.status = ApprovalStatus.ESCALATED
        elif decision == ApprovalDecision.WITHDRAW:
            self.status = ApprovalStatus.WITHDRAWN
        self.updated_by = by
        self.save(update_fields=["decision", "note", "decided_by", "decided_at", "status", "updated_by", "updated_at"])