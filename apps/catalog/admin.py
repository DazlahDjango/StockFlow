from django.contrib import admin
from django.utils.html import format_html

from apps.catalog.models import Category, Product, ProductAttribute, ProductAttributeValue, ProductImage, ProductVariant, UnitOfMeasure

__all__ = [
    "CategoryAdmin",
    "UnitOfMeasureAdmin",
    "ProductAdmin",
    "ProductAttributeAdmin",
    "ProductAttributeValueAdmin",
    "ProductVariantAdmin",
    "ProductImageAdmin",
]


class TenantScopedAdminMixin:
    tenant_field = "tenant"

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if request.user.is_superuser:
            return qs
        tenant_id = getattr(request, "tenant_id", None)
        if tenant_id is None:
            tenant = getattr(request, "tenant", None)
            tenant_id = getattr(tenant, "id", None)
        if tenant_id is None:
            return qs.none()
        return qs.filter(**{self.tenant_field: tenant_id})

    def save_model(self, request, obj, form, change):
        if not change and getattr(obj, "tenant_id", None) is None:
            tenant = getattr(request, "tenant", None)
            if tenant is not None:
                obj.tenant = tenant
        if getattr(obj, "created_by_id", None) is None and request.user.is_authenticated:
            obj.created_by = request.user
        obj.updated_by = request.user if request.user.is_authenticated else None
        super().save_model(request, obj, form, change)


@admin.register(Category)
class CategoryAdmin(TenantScopedAdminMixin, admin.ModelAdmin):
    list_display = ("name", "slug", "parent", "status", "depth", "is_featured", "is_deleted", "created_at")
    list_filter = ("status", "is_featured", "is_deleted", "depth")
    search_fields = ("name", "slug", "description")
    readonly_fields = ("path", "depth", "created_at", "updated_at", "deleted_at", "deleted_by")
    ordering = ("path", "display_order", "name")
    list_per_page = 50
    raw_id_fields = ("parent",)
    fieldsets = (
        (None, {"fields": ("tenant", "name", "slug", "description", "parent", "status")}),
        ("Hierarchy", {"fields": ("path", "depth")}),
        ("Presentation", {"fields": ("display_order", "is_featured", "metadata")}),
        ("Audit", {"fields": ("created_by", "updated_by", "created_at", "updated_at", "is_deleted", "deleted_at", "deleted_by")}),
    )


@admin.register(UnitOfMeasure)
class UnitOfMeasureAdmin(TenantScopedAdminMixin, admin.ModelAdmin):
    list_display = ("name", "code", "symbol", "uom_type", "status", "is_base_unit", "is_default", "is_deleted")
    list_filter = ("uom_type", "status", "is_base_unit", "is_default", "is_deleted")
    search_fields = ("name", "code", "symbol")
    readonly_fields = ("created_at", "updated_at", "deleted_at", "deleted_by")
    ordering = ("uom_type", "display_order", "name")
    list_per_page = 50
    fieldsets = (
        (None, {"fields": ("tenant", "name", "code", "symbol", "uom_type", "status")}),
        ("Configuration", {"fields": ("is_base_unit", "is_default", "conversion_factor", "precision", "display_order")}),
        ("Metadata", {"fields": ("metadata",)}),
        ("Audit", {"fields": ("created_by", "updated_by", "created_at", "updated_at", "is_deleted", "deleted_at", "deleted_by")}),
    )


@admin.register(Product)
class ProductAdmin(TenantScopedAdminMixin, admin.ModelAdmin):
    list_display = ("name", "sku", "barcode", "category", "product_type", "status", "is_stock_tracked", "is_sellable", "is_deleted")
    list_filter = ("product_type", "status", "lifecycle_stage", "is_stock_tracked", "is_purchasable", "is_sellable", "is_featured", "is_deleted")
    search_fields = ("name", "sku", "barcode", "slug", "short_description", "description")
    readonly_fields = ("created_at", "updated_at", "deleted_at", "deleted_by", "slug_display")
    ordering = ("name",)
    list_per_page = 50
    raw_id_fields = ("category", "unit_of_measure")
    autocomplete_fields = ("category", "unit_of_measure")
    fieldsets = (
        (None, {"fields": ("tenant", "name", "slug", "sku", "barcode", "short_description", "description")}),
        ("Classification", {"fields": ("category", "unit_of_measure", "product_type", "status", "lifecycle_stage", "is_featured")}),
        ("Behavior", {"fields": ("is_stock_tracked", "is_purchasable", "is_sellable")}),
        ("Stock Policy", {"fields": ("low_stock_threshold", "reorder_point", "reorder_quantity")}),
        ("Pricing", {"fields": ("cost_price", "sell_price", "currency")}),
        ("Dimensions", {"fields": ("weight", "length", "width", "height")}),
        ("Metadata", {"fields": ("tags", "metadata")}),
        ("Audit", {"fields": ("created_by", "updated_by", "created_at", "updated_at", "is_deleted", "deleted_at", "deleted_by")}),
    )

    def slug_display(self, obj):
        return format_html("<code>{}</code>", obj.slug or "")


@admin.register(ProductAttribute)
class ProductAttributeAdmin(TenantScopedAdminMixin, admin.ModelAdmin):
    list_display = ("name", "code", "scope", "value_type", "status", "is_required", "is_filterable", "is_deleted")
    list_filter = ("scope", "status", "is_required", "is_filterable", "is_variant_defining", "is_deleted")
    search_fields = ("name", "code", "description")
    readonly_fields = ("created_at", "updated_at", "deleted_at", "deleted_by")
    ordering = ("scope", "display_order", "name")
    list_per_page = 50
    fieldsets = (
        (None, {"fields": ("tenant", "name", "code", "description", "scope", "value_type", "status")}),
        ("Behavior", {"fields": ("is_required", "is_filterable", "is_variant_defining", "display_order")}),
        ("Validation", {"fields": ("default_value", "allowed_values", "validation_rules")}),
        ("Metadata", {"fields": ("metadata",)}),
        ("Audit", {"fields": ("created_by", "updated_by", "created_at", "updated_at", "is_deleted", "deleted_at", "deleted_by")}),
    )


@admin.register(ProductAttributeValue)
class ProductAttributeValueAdmin(TenantScopedAdminMixin, admin.ModelAdmin):
    list_display = ("attribute", "product", "variant", "value_preview", "is_deleted")
    list_filter = ("attribute__scope", "is_deleted")
    search_fields = ("attribute__name", "attribute__code", "value_text")
    readonly_fields = ("created_at", "updated_at", "deleted_at", "deleted_by", "value_preview")
    ordering = ("attribute__display_order", "display_order")
    list_per_page = 50
    raw_id_fields = ("attribute", "product", "variant")

    def value_preview(self, obj):
        if obj.value_text:
            return obj.value_text[:80]
        if obj.value_number is not None:
            return obj.value_number
        if obj.value_boolean is not None:
            return obj.value_boolean
        if obj.value_date:
            return obj.value_date
        if obj.value_datetime:
            return obj.value_datetime
        if obj.value_json:
            return str(obj.value_json)[:80]
        return ""


@admin.register(ProductVariant)
class ProductVariantAdmin(TenantScopedAdminMixin, admin.ModelAdmin):
    list_display = ("name", "sku", "product", "status", "is_default", "is_stock_tracked", "is_deleted")
    list_filter = ("status", "is_default", "is_stock_tracked", "is_deleted")
    search_fields = ("name", "sku", "barcode", "product__name")
    readonly_fields = ("created_at", "updated_at", "deleted_at", "deleted_by")
    ordering = ("product_id", "display_order", "name")
    list_per_page = 50
    raw_id_fields = ("product",)
    autocomplete_fields = ("product",)
    fieldsets = (
        (None, {"fields": ("tenant", "product", "name", "sku", "barcode", "status")}),
        ("Behavior", {"fields": ("is_default", "is_stock_tracked", "display_order")}),
        ("Pricing", {"fields": ("cost_price", "sell_price")}),
        ("Dimensions", {"fields": ("weight", "length", "width", "height")}),
        ("Metadata", {"fields": ("attributes", "metadata")}),
        ("Audit", {"fields": ("created_by", "updated_by", "created_at", "updated_at", "is_deleted", "deleted_at", "deleted_by")}),
    )


@admin.register(ProductImage)
class ProductImageAdmin(TenantScopedAdminMixin, admin.ModelAdmin):
    list_display = ("product", "variant", "role", "is_primary", "display_order", "is_deleted")
    list_filter = ("role", "is_primary", "is_deleted")
    search_fields = ("product__name", "product__sku", "alt_text", "url")
    readonly_fields = ("created_at", "updated_at", "deleted_at", "deleted_by")
    ordering = ("product_id", "display_order")
    list_per_page = 50
    raw_id_fields = ("product", "variant")
    autocomplete_fields = ("product",)
    fieldsets = (
        (None, {"fields": ("tenant", "product", "variant", "url", "alt_text", "role")}),
        ("Presentation", {"fields": ("is_primary", "display_order", "width", "height", "file_size", "checksum")}),
        ("Metadata", {"fields": ("metadata",)}),
        ("Audit", {"fields": ("created_by", "updated_by", "created_at", "updated_at", "is_deleted", "deleted_at", "deleted_by")}),
    )