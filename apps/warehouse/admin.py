from django.contrib import admin
from django.utils.translation import gettext_lazy as _

from apps.warehouse.models import Location, UserWarehouseAssignment, Warehouse, WarehouseCapacity, WarehouseSettings


class WarehouseSettingsInline(admin.StackedInline):
    model = WarehouseSettings
    extra = 0
    can_delete = False
    max_num = 1
    fieldsets = (
        (_("Policies"), {"fields": ("allow_negative_stock", "require_location_on_movement", "require_bin_on_movement", "require_assignment_for_operations", "location_capacity_enforcement", "location_code_strategy")}),
        (_("Default Locations"), {"fields": ("default_receiving_location", "default_dispatch_location", "default_returns_location", "default_quarantine_location")}),
        (_("Customization"), {"fields": ("barcode_prefix", "label_template", "operating_hours", "custom_labels", "custom_units", "custom_priorities", "custom_settings")}),
    )
    readonly_fields = ("created_at", "updated_at", "created_by", "updated_by")


class LocationInline(admin.TabularInline):
    model = Location
    extra = 0
    fields = ("code", "name", "location_type", "status", "parent", "path", "depth")
    readonly_fields = ("path", "depth")
    show_change_link = True


class UserWarehouseAssignmentInline(admin.TabularInline):
    model = UserWarehouseAssignment
    extra = 0
    fields = ("user", "role", "status", "is_primary", "assigned_at", "revoked_at")
    readonly_fields = ("assigned_at", "revoked_at")
    show_change_link = True


class WarehouseCapacityInline(admin.TabularInline):
    model = WarehouseCapacity
    extra = 0
    fields = ("location", "unit", "custom_unit", "capacity", "used", "is_enabled")
    show_change_link = True


@admin.register(Warehouse)
class WarehouseAdmin(admin.ModelAdmin):
    list_display = ("code", "name", "warehouse_type", "status", "visibility", "is_default", "tenant", "created_at")
    list_filter = ("status", "warehouse_type", "visibility", "is_default", "is_deleted")
    search_fields = ("code", "name", "slug", "email", "phone", "city", "country")
    readonly_fields = ("created_at", "updated_at", "created_by", "updated_by", "activated_at", "suspended_at", "archived_at", "is_deleted", "deleted_at", "deleted_by")
    fieldsets = (
        (_("Identity"), {"fields": ("tenant", "code", "slug", "name", "description", "warehouse_type", "status", "visibility", "code_strategy", "is_default")}),
        (_("Address"), {"fields": ("address_line_1", "address_line_2", "city", "state", "postal_code", "country", "latitude", "longitude")}),
        (_("Contact"), {"fields": ("contact_name", "phone", "email", "timezone", "currency")}),
        (_("Metadata"), {"fields": ("metadata",)}),
        (_("Timestamps"), {"fields": ("created_at", "created_by", "updated_at", "updated_by", "activated_at", "suspended_at", "archived_at", "is_deleted", "deleted_at", "deleted_by")}),
    )
    inlines = (WarehouseSettingsInline, LocationInline, UserWarehouseAssignmentInline, WarehouseCapacityInline)
    list_select_related = ("tenant",)

    def get_queryset(self, request):
        return Warehouse.all_objects.select_related("tenant").all()


@admin.register(Location)
class LocationAdmin(admin.ModelAdmin):
    list_display = ("code", "name", "warehouse", "location_type", "status", "path", "depth", "is_pickable", "is_receivable")
    list_filter = ("location_type", "status", "is_pickable", "is_receivable", "is_deleted")
    search_fields = ("code", "name", "slug", "barcode", "path")
    readonly_fields = ("path", "depth", "created_at", "updated_at", "created_by", "updated_by", "is_deleted", "deleted_at", "deleted_by")
    list_select_related = ("warehouse", "parent")

    def get_queryset(self, request):
        return Location.all_objects.select_related("warehouse", "parent").all()


@admin.register(WarehouseSettings)
class WarehouseSettingsAdmin(admin.ModelAdmin):
    list_display = ("warehouse", "allow_negative_stock", "require_location_on_movement", "location_capacity_enforcement", "location_code_strategy", "updated_at")
    list_filter = ("allow_negative_stock", "require_location_on_movement", "require_bin_on_movement", "require_assignment_for_operations", "location_capacity_enforcement", "location_code_strategy")
    search_fields = ("warehouse__code", "warehouse__name")
    readonly_fields = ("created_at", "updated_at", "created_by", "updated_by")
    list_select_related = ("warehouse",)


@admin.register(UserWarehouseAssignment)
class UserWarehouseAssignmentAdmin(admin.ModelAdmin):
    list_display = ("user", "warehouse", "role", "status", "is_primary", "assigned_at", "revoked_at")
    list_filter = ("role", "status", "is_primary", "is_deleted")
    search_fields = ("user__email", "user__first_name", "user__last_name", "warehouse__code", "warehouse__name")
    readonly_fields = ("assigned_at", "revoked_at", "created_at", "updated_at", "created_by", "updated_by", "is_deleted", "deleted_at", "deleted_by")
    list_select_related = ("user", "warehouse")


@admin.register(WarehouseCapacity)
class WarehouseCapacityAdmin(admin.ModelAdmin):
    list_display = ("warehouse", "location", "unit", "custom_unit", "capacity", "used", "is_enabled")
    list_filter = ("unit", "is_enabled", "is_deleted")
    search_fields = ("warehouse__code", "warehouse__name", "location__code", "location__name")
    readonly_fields = ("created_at", "updated_at", "created_by", "updated_by", "is_deleted", "deleted_at", "deleted_by")
    list_select_related = ("warehouse", "location")