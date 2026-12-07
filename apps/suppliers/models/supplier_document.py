# apps/suppliers/models/supplier_document.py

from django.db import models

from apps.common.models.tenant_scoped import TenantScopedModel
from apps.suppliers.constants import (
    SUPPLIER_DOCUMENT_FILE_NAME_MAX_LENGTH,
    SUPPLIER_DOCUMENT_MIME_MAX_LENGTH,
    SUPPLIER_DOCUMENT_TITLE_MAX_LENGTH,
    SupplierDocumentStatus,
    SupplierDocumentType,
)
from apps.suppliers.managers.supplier_document import SupplierDocumentManager
from apps.suppliers.validators import (
    validate_document_extension,
    validate_document_file_name,
    validate_document_mime_type,
    validate_document_size,
    validate_document_title,
)


class SupplierDocument(TenantScopedModel):
    supplier = models.ForeignKey("suppliers.Supplier", on_delete=models.CASCADE, related_name="documents", db_index=True)
    document_type = models.CharField(max_length=32, choices=SupplierDocumentType.choices, default=SupplierDocumentType.OTHER, db_index=True)
    status = models.CharField(max_length=16, choices=SupplierDocumentStatus.choices, default=SupplierDocumentStatus.PENDING, db_index=True)
    title = models.CharField(max_length=SUPPLIER_DOCUMENT_TITLE_MAX_LENGTH)
    description = models.TextField(blank=True, default="")
    file = models.FileField(upload_to="suppliers/documents/%Y/%m/")
    file_name = models.CharField(max_length=SUPPLIER_DOCUMENT_FILE_NAME_MAX_LENGTH)
    file_extension = models.CharField(max_length=16, db_index=True)
    mime_type = models.CharField(max_length=SUPPLIER_DOCUMENT_MIME_MAX_LENGTH)
    size_bytes = models.PositiveBigIntegerField()
    checksum = models.CharField(max_length=128, blank=True, default="", db_index=True)
    version = models.PositiveIntegerField(default=1)
    replaces = models.ForeignKey("suppliers.SupplierDocument", null=True, blank=True, on_delete=models.SET_NULL, related_name="replaced_by", db_index=True)
    expires_at = models.DateField(null=True, blank=True, db_index=True)
    is_verified = models.BooleanField(default=False, db_index=True)
    verified_at = models.DateTimeField(null=True, blank=True)
    verified_by = models.ForeignKey("accounts.User", null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    rejection_reason = models.TextField(blank=True, default="")
    metadata = models.JSONField(default=dict, blank=True)

    objects = SupplierDocumentManager()

    class Meta:
        db_table = "suppliers_supplier_document"
        verbose_name = "Supplier Document"
        verbose_name_plural = "Supplier Documents"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["tenant", "supplier", "is_deleted"]),
            models.Index(fields=["tenant", "supplier", "document_type", "is_deleted"]),
            models.Index(fields=["tenant", "status"]),
            models.Index(fields=["tenant", "expires_at"]),
        ]

    def __str__(self):
        return f"{self.document_type} - {self.title}"

    def clean(self):
        self.title = validate_document_title(self.title)
        self.file_name = validate_document_file_name(self.file_name)
        self.mime_type = validate_document_mime_type(self.mime_type)
        self.file_extension = validate_document_extension(self.file_extension)
        self.size_bytes = validate_document_size(self.size_bytes)

    @property
    def is_expired(self):
        if self.expires_at is None:
            return False
        from django.utils import timezone
        return self.expires_at < timezone.now().date()

    @property
    def is_pending_review(self):
        return self.status == SupplierDocumentStatus.PENDING