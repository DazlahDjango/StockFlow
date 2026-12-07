# apps/suppliers/admin.py

from django.contrib import admin

from apps.suppliers.models import (
    Supplier,
    SupplierAddress,
    SupplierBankAccount,
    SupplierCategory,
    SupplierContact,
    SupplierDocument,
    SupplierNote,
    SupplierQuota,
    SupplierSetting,
)

__all__ = [
    "SupplierAdmin",
    "SupplierContactAdmin",
    "SupplierAddressAdmin",
    "SupplierDocumentAdmin",
    "SupplierCategoryAdmin",
    "SupplierBankAccountAdmin",
    "SupplierNoteAdmin",
    "SupplierSettingAdmin",
    "SupplierQuotaAdmin",
]


class _TenantScopedAdmin(admin.ModelAdmin):
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        tenant = getattr(request, "tenant", None)
        if tenant is not None:
            return qs.filter(tenant=tenant)
        user = getattr(request, "user", None)
        if user is not None and not user.is_superuser:
            return qs.none()
        return qs


@admin.register(Supplier)
class SupplierAdmin(_TenantScopedAdmin):
    list_display = ("code", "name", "status", "type", "risk_level", "is_preferred", "is_blocked_for_procurement", "tenant", "created_at")
    list_filter = ("status", "type", "risk_level", "is_preferred", "is_blocked_for_procurement", "is_deleted")
    search_fields = ("code", "name", "legal_name", "email", "phone", "tax_id", "vat_number")
    readonly_fields = ("id", "created_at", "updated_at", "activated_at", "blocked_at", "archived_at", "deleted_at", "deleted_by")
    raw_id_fields = ("tenant", "created_by", "updated_by")
    ordering = ("-created_at",)


@admin.register(SupplierContact)
class SupplierContactAdmin(_TenantScopedAdmin):
    list_display = ("name", "supplier", "role", "email", "phone", "is_primary", "tenant", "created_at")
    list_filter = ("role", "is_primary", "receives_notifications", "is_deleted")
    search_fields = ("name", "email", "phone", "mobile", "department", "title")
    raw_id_fields = ("tenant", "supplier", "created_by", "updated_by")
    readonly_fields = ("id", "created_at", "updated_at", "deleted_at", "deleted_by")


@admin.register(SupplierAddress)
class SupplierAddressAdmin(_TenantScopedAdmin):
    list_display = ("label", "supplier", "address_type", "city", "country", "is_default", "tenant", "created_at")
    list_filter = ("address_type", "is_default", "country", "is_deleted")
    search_fields = ("label", "line1", "line2", "city", "state", "postal_code")
    raw_id_fields = ("tenant", "supplier", "created_by", "updated_by")
    readonly_fields = ("id", "created_at", "updated_at", "deleted_at", "deleted_by")


@admin.register(SupplierDocument)
class SupplierDocumentAdmin(_TenantScopedAdmin):
    list_display = ("title", "supplier", "document_type", "status", "is_verified", "expires_at", "tenant", "created_at")
    list_filter = ("document_type", "status", "is_verified", "is_deleted")
    search_fields = ("title", "file_name", "description")
    raw_id_fields = ("tenant", "supplier", "verified_by", "replaces", "created_by", "updated_by")
    readonly_fields = ("id", "checksum", "size_bytes", "mime_type", "file_extension", "created_at", "updated_at", "deleted_at", "deleted_by")


@admin.register(SupplierCategory)
class SupplierCategoryAdmin(_TenantScopedAdmin):
    list_display = ("name", "slug", "parent", "is_active", "sort_order", "tenant", "created_at")
    list_filter = ("is_active", "is_deleted")
    search_fields = ("name", "slug", "description")
    raw_id_fields = ("tenant", "parent", "created_by", "updated_by")
    readonly_fields = ("id", "created_at", "updated_at", "deleted_at", "deleted_by")


@admin.register(SupplierBankAccount)
class SupplierBankAccountAdmin(_TenantScopedAdmin):
    list_display = ("account_name", "supplier", "account_type", "currency", "is_primary", "is_verified", "tenant", "created_at")
    list_filter = ("account_type", "is_primary", "is_verified", "currency", "is_deleted")
    search_fields = ("account_name", "account_holder", "bank_name", "branch")
    raw_id_fields = ("tenant", "supplier", "verified_by", "created_by", "updated_by")
    readonly_fields = ("id", "created_at", "updated_at", "verified_at", "deleted_at", "deleted_by")


@admin.register(SupplierNote)
class SupplierNoteAdmin(_TenantScopedAdmin):
    list_display = ("title", "supplier", "visibility", "is_pinned", "tenant", "created_at")
    list_filter = ("visibility", "is_pinned", "is_deleted")
    search_fields = ("title", "body")
    raw_id_fields = ("tenant", "supplier", "created_by", "updated_by")
    readonly_fields = ("id", "created_at", "updated_at", "deleted_at", "deleted_by")


@admin.register(SupplierSetting)
class SupplierSettingAdmin(_TenantScopedAdmin):
    list_display = ("key", "tenant", "is_enabled", "updated_at")
    list_filter = ("is_enabled", "is_deleted")
    search_fields = ("key",)
    raw_id_fields = ("tenant", "created_by", "updated_by")
    readonly_fields = ("id", "created_at", "updated_at", "deleted_at", "deleted_by")


@admin.register(SupplierQuota)
class SupplierQuotaAdmin(_TenantScopedAdmin):
    list_display = ("key", "tenant", "limit", "used", "updated_at")
    list_filter = ("is_deleted",)
    search_fields = ("key",)
    raw_id_fields = ("tenant", "created_by", "updated_by")
    readonly_fields = ("id", "created_at", "updated_at", "deleted_at", "deleted_by")