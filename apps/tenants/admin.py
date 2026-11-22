from django.contrib import admin

from apps.tenants.models import Tenant, TenantDomain, TenantInvitation, TenantMembership, TenantSettings


@admin.register(Tenant)
class TenantAdmin(admin.ModelAdmin):
    list_display = ("slug", "name", "status", "owner", "country", "currency", "created_at")
    list_filter = ("status", "country", "currency", "is_deleted")
    search_fields = ("slug", "name", "legal_name", "owner__email", "contact_email")
    readonly_fields = ("slug", "status", "owner", "suspended_at", "archived_at", "is_deleted", "deleted_at", "deleted_by", "created_at", "updated_at", "created_by", "updated_by")
    ordering = ("name",)
    date_hierarchy = "created_at"
    fieldsets = (
        ("Identity", {"fields": ("slug", "name", "legal_name", "owner", "status")}),
        ("Contact", {"fields": ("contact_email", "contact_phone")}),
        ("Locale", {"fields": ("country", "currency", "timezone")}),
        ("Lifecycle", {"fields": ("suspended_at", "archived_at")}),
        ("Audit", {"fields": ("is_deleted", "deleted_at", "deleted_by", "created_at", "created_by", "updated_at", "updated_by")}),
    )

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(TenantMembership)
class TenantMembershipAdmin(admin.ModelAdmin):
    list_display = ("user", "tenant", "role", "status", "is_active", "accepted_at", "created_at")
    list_filter = ("role", "status", "is_active", "is_deleted")
    search_fields = ("user__email", "tenant__slug", "tenant__name")
    readonly_fields = ("tenant", "user", "role", "status", "is_active", "invited_at", "accepted_at", "suspended_at", "removed_at", "invited_by", "is_deleted", "deleted_at", "deleted_by", "created_at", "updated_at", "created_by", "updated_by")
    ordering = ("tenant_id", "user__email")
    date_hierarchy = "created_at"

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(TenantInvitation)
class TenantInvitationAdmin(admin.ModelAdmin):
    list_display = ("email", "tenant", "role", "status", "expires_at", "created_at")
    list_filter = ("role", "status")
    search_fields = ("email", "tenant__slug", "tenant__name", "token_hash")
    readonly_fields = ("tenant", "email", "role", "token_hash", "status", "invited_by", "accepted_by", "accepted_at", "declined_at", "revoked_at", "expired_at", "expires_at", "created_at", "updated_at", "created_by", "updated_by")
    ordering = ("-created_at",)
    date_hierarchy = "created_at"

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(TenantDomain)
class TenantDomainAdmin(admin.ModelAdmin):
    list_display = ("hostname", "tenant", "status", "is_primary", "verified_at", "created_at")
    list_filter = ("status", "is_primary")
    search_fields = ("hostname", "tenant__slug", "tenant__name")
    readonly_fields = ("tenant", "hostname", "status", "verification_token", "verified_at", "failed_at", "is_primary", "created_at", "updated_at", "created_by", "updated_by")
    ordering = ("-is_primary", "hostname")
    date_hierarchy = "created_at"

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(TenantSettings)
class TenantSettingsAdmin(admin.ModelAdmin):
    list_display = ("tenant", "currency", "timezone", "locale", "allow_negative_stock", "require_po_approval", "require_stock_adjustment_reason")
    list_filter = ("allow_negative_stock", "require_po_approval", "require_stock_adjustment_reason", "locale")
    search_fields = ("tenant__slug", "tenant__name")
    readonly_fields = ("tenant", "created_at", "updated_at", "created_by", "updated_by")
    ordering = ("tenant__name",)
    fieldsets = (
        ("Tenant", {"fields": ("tenant",)}),
        ("Inventory Policy", {"fields": ("allow_negative_stock", "require_stock_adjustment_reason")}),
        ("Procurement Policy", {"fields": ("require_po_approval", "po_approval_threshold")}),
        ("Warehouse", {"fields": ("default_warehouse_code",)}),
        ("Locale", {"fields": ("currency", "timezone", "locale")}),
        ("Audit", {"fields": ("created_at", "created_by", "updated_at", "updated_by")}),
    )

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False