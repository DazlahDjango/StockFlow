# apps/sales/admin.py

from django.contrib import admin
from django.utils.html import format_html

from apps.sales.models import (
    Cancellation,
    Customer,
    CustomerContact,
    Dispatch,
    Fulfilment,
    Reservation,
    ReturnOrder,
    ReturnOrderLine,
    SalesNote,
    SalesOrder,
    SalesOrderLine,
    SalesPolicy,
    SalesSequence,
)


class SalesOrderLineInline(admin.TabularInline):
    model = SalesOrderLine
    extra = 0
    fields = ("position", "sku", "quantity_ordered", "quantity_reserved", "quantity_fulfilled", "quantity_dispatched", "unit_price", "status")
    readonly_fields = ("quantity_reserved", "quantity_fulfilled", "quantity_dispatched")


@admin.register(SalesOrder)
class SalesOrderAdmin(admin.ModelAdmin):
    list_display = ("order_number", "tenant", "customer", "status", "priority", "total_amount", "balance_due", "created_at")
    list_filter = ("status", "priority", "source", "approval_status", "currency")
    search_fields = ("order_number", "external_reference", "customer__name", "customer_name")
    readonly_fields = ("order_number", "created_at", "updated_at", "created_by", "updated_by")
    inlines = (SalesOrderLineInline,)
    date_hierarchy = "created_at"


@admin.register(SalesOrderLine)
class SalesOrderLineAdmin(admin.ModelAdmin):
    list_display = ("order", "sku", "quantity_ordered", "unit_price", "status", "total_amount")
    list_filter = ("status", "discount_type")
    search_fields = ("sku", "product_name", "order__order_number")


@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = ("order", "line", "product", "warehouse", "status", "quantity_reserved", "expires_at")
    list_filter = ("status",)
    search_fields = ("order__order_number", "reference")


@admin.register(Fulfilment)
class FulfilmentAdmin(admin.ModelAdmin):
    list_display = ("fulfilment_number", "order", "warehouse", "status", "quantity_required", "quantity_fulfilled")
    list_filter = ("status",)
    search_fields = ("fulfilment_number", "order__order_number")


@admin.register(Dispatch)
class DispatchAdmin(admin.ModelAdmin):
    list_display = ("dispatch_number", "order", "carrier", "tracking_number", "status", "dispatched_at", "delivered_at")
    list_filter = ("status", "carrier")
    search_fields = ("dispatch_number", "tracking_number", "order__order_number")


@admin.register(Cancellation)
class CancellationAdmin(admin.ModelAdmin):
    list_display = ("order", "status", "reason", "requested_by", "approved_by", "created_at")
    list_filter = ("status", "reason")
    search_fields = ("order__order_number", "reason_details")


@admin.register(ReturnOrder)
class ReturnOrderAdmin(admin.ModelAdmin):
    list_display = ("return_number", "order", "customer", "status", "reason", "quantity_returned", "refund_amount")
    list_filter = ("status", "reason")
    search_fields = ("return_number", "order__order_number", "reason_details")


@admin.register(ReturnOrderLine)
class ReturnOrderLineAdmin(admin.ModelAdmin):
    list_display = ("return_order", "sku", "quantity_returned", "quantity_processed", "disposition")
    list_filter = ("disposition",)
    search_fields = ("sku", "product_name", "return_order__return_number")


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ("customer_number", "name", "tenant", "status", "tier", "email", "credit_limit", "credit_used")
    list_filter = ("status", "customer_type", "tier", "payment_terms")
    search_fields = ("customer_number", "name", "email", "phone", "company_name")
    readonly_fields = ("customer_number", "created_at", "updated_at", "credit_used", "first_order_at", "last_order_at")


@admin.register(CustomerContact)
class CustomerContactAdmin(admin.ModelAdmin):
    list_display = ("customer", "first_name", "last_name", "contact_type", "email", "is_primary", "is_active")
    list_filter = ("contact_type", "is_primary", "is_active")
    search_fields = ("first_name", "last_name", "email", "phone", "customer__customer_number")


@admin.register(SalesPolicy)
class SalesPolicyAdmin(admin.ModelAdmin):
    list_display = ("tenant", "key", "group", "is_enabled", "is_required", "is_overridable", "updated_at")
    list_filter = ("group", "is_enabled", "is_required", "is_overridable")
    search_fields = ("key", "description")
    readonly_fields = ("created_at", "updated_at")


@admin.register(SalesSequence)
class SalesSequenceAdmin(admin.ModelAdmin):
    list_display = ("tenant", "key", "prefix", "current_value", "padding", "updated_at")
    list_filter = ("key",)
    search_fields = ("key",)


@admin.register(SalesNote)
class SalesNoteAdmin(admin.ModelAdmin):
    list_display = ("note_type", "visibility", "order", "customer", "pinned", "created_at")
    list_filter = ("note_type", "visibility", "pinned")
    search_fields = ("title", "body")