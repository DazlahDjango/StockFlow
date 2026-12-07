# apps/suppliers/models/supplier_note.py

from django.db import models

from apps.common.models.tenant_scoped import TenantScopedModel
from apps.suppliers.constants import (
    SUPPLIER_NOTE_BODY_MAX_LENGTH,
    SUPPLIER_NOTE_TITLE_MAX_LENGTH,
    SupplierNoteVisibility,
)
from apps.suppliers.managers.supplier_note import SupplierNoteManager
from apps.suppliers.validators import validate_note_body, validate_note_title


class SupplierNote(TenantScopedModel):
    supplier = models.ForeignKey("suppliers.Supplier", on_delete=models.CASCADE, related_name="supplier_notes", db_index=True)
    title = models.CharField(max_length=SUPPLIER_NOTE_TITLE_MAX_LENGTH)
    body = models.TextField(max_length=SUPPLIER_NOTE_BODY_MAX_LENGTH)
    visibility = models.CharField(max_length=16, choices=SupplierNoteVisibility.choices, default=SupplierNoteVisibility.INTERNAL, db_index=True)
    is_pinned = models.BooleanField(default=False, db_index=True)
    metadata = models.JSONField(default=dict, blank=True)

    objects = SupplierNoteManager()

    class Meta:
        db_table = "suppliers_supplier_note"
        verbose_name = "Supplier Note"
        verbose_name_plural = "Supplier Notes"
        ordering = ["-is_pinned", "-created_at"]
        indexes = [
            models.Index(fields=["tenant", "supplier", "is_deleted"]),
            models.Index(fields=["tenant", "supplier", "visibility"]),
        ]

    def __str__(self):
        return self.title

    def clean(self):
        self.title = validate_note_title(self.title)
        self.body = validate_note_body(self.body)