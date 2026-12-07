# apps/sales/models/sales_note.py

from django.db import models

from apps.common.models.tenant_scoped import TenantScopedModel
from apps.sales.constants import (
    SALES_NOTES_MAX_LENGTH,
    SalesNoteType,
    SalesNoteVisibility,
)
from apps.sales.managers.sales_policy import SalesPolicyManager


class SalesNote(TenantScopedModel):
    order = models.ForeignKey("sales.SalesOrder", null=True, blank=True, on_delete=models.CASCADE, related_name="notes_records", db_index=True)
    customer = models.ForeignKey("sales.Customer", null=True, blank=True, on_delete=models.CASCADE, related_name="notes_records", db_index=True)
    note_type = models.CharField(max_length=32, choices=SalesNoteType.choices, default=SalesNoteType.INTERNAL, db_index=True)
    visibility = models.CharField(max_length=16, choices=SalesNoteVisibility.choices, default=SalesNoteVisibility.TEAM, db_index=True)
    title = models.CharField(max_length=255, blank=True, default="")
    body = models.TextField(max_length=SALES_NOTES_MAX_LENGTH)
    pinned = models.BooleanField(default=False, db_index=True)
    metadata = models.JSONField(default=dict, blank=True)

    objects = SalesPolicyManager()

    class Meta:
        db_table = "sales_note"
        ordering = ["-pinned", "-created_at"]
        indexes = [
            models.Index(fields=["tenant", "order"]),
            models.Index(fields=["tenant", "customer"]),
            models.Index(fields=["tenant", "note_type"]),
            models.Index(fields=["tenant", "visibility"]),
        ]

    def __str__(self):
        return f"{self.note_type}:{self.title or self.id}"