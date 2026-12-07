from django.contrib import admin

from apps.procurement.models import Approval, GoodsReceipt, GoodsReceiptLine, PurchaseOrder, PurchaseOrderLine, PurchaseRequest, PurchaseRequestLine, Sequence, SupplierOrderReference


@admin.register(PurchaseRequest)
class PurchaseRequestAdmin(admin.ModelAdmin):
    list_display = ("reference", "title", "status", "tenant", "warehouse", "requested_by", "created_at")
    list_filter = ("status", "created_at")
    search_fields = ("reference", "title", "external_reference")
    readonly_fields = ("created_at", "updated_at", "created_by", "updated_by", "submitted_at", "decided_at", "cancelled_at", "converted_at", "closed_at")
    ordering = ("-created_at",)


@admin.register(PurchaseRequestLine)
class PurchaseRequestLineAdmin(admin.ModelAdmin):
    list_display = ("purchase_request", "product_name", "product_sku", "quantity", "estimated_unit_price", "line_total", "position")
    list_filter = ("created_at",)
    search_fields = ("product_name", "product_sku")
    readonly_fields = ("created_at", "updated_at", "created_by", "updated_by")
    ordering = ("purchase_request_id", "position")


@admin.register(PurchaseOrder)
class PurchaseOrderAdmin(admin.ModelAdmin):
    list_display = ("reference", "status", "priority", "tenant", "supplier", "destination_warehouse", "expected_delivery_date", "created_at")
    list_filter = ("status", "priority", "created_at")
    search_fields = ("reference", "supplier_reference", "tracking_number", "external_reference")
    readonly_fields = ("created_at", "updated_at", "created_by", "updated_by", "submitted_at", "approved_at", "rejected_at", "cancelled_at", "closed_at")
    ordering = ("-created_at",)


@admin.register(PurchaseOrderLine)
class PurchaseOrderLineAdmin(admin.ModelAdmin):
    list_display = ("purchase_order", "product_name", "product_sku", "quantity", "received_quantity", "unit_price", "line_total", "position")
    list_filter = ("created_at",)
    search_fields = ("product_name", "product_sku")
    readonly_fields = ("created_at", "updated_at", "created_by", "updated_by")
    ordering = ("purchase_order_id", "position")


@admin.register(Approval)
class ApprovalAdmin(admin.ModelAdmin):
    list_display = ("target_type", "target_id", "step_order", "status", "decision", "assigned_to", "decided_by", "decided_at")
    list_filter = ("status", "decision", "target_type")
    search_fields = ("target_type", "target_id", "required_role")
    readonly_fields = ("created_at", "updated_at", "created_by", "updated_by", "decided_at")
    ordering = ("target_type", "target_id", "step_order")


@admin.register(GoodsReceipt)
class GoodsReceiptAdmin(admin.ModelAdmin):
    list_display = ("reference", "status", "purchase_order", "supplier", "warehouse", "received_at", "posted_at")
    list_filter = ("status", "received_at", "posted_at")
    search_fields = ("reference", "supplier_reference", "tracking_number", "external_reference")
    readonly_fields = ("created_at", "updated_at", "created_by", "updated_by", "received_at", "posted_at", "cancelled_at", "reversed_at")
    ordering = ("-created_at",)


@admin.register(GoodsReceiptLine)
class GoodsReceiptLineAdmin(admin.ModelAdmin):
    list_display = ("goods_receipt", "purchase_order_line", "product_name", "product_sku", "quantity", "status", "position")
    list_filter = ("status", "created_at")
    search_fields = ("product_name", "product_sku")
    readonly_fields = ("created_at", "updated_at", "created_by", "updated_by")
    ordering = ("goods_receipt_id", "position")


@admin.register(Sequence)
class SequenceAdmin(admin.ModelAdmin):
    list_display = ("scope", "name", "prefix", "padding", "step", "next_value", "reset_policy", "is_active", "tenant")
    list_filter = ("scope", "reset_policy", "is_active")
    search_fields = ("name", "prefix")
    readonly_fields = ("created_at", "updated_at", "created_by", "updated_by", "last_reset_at")
    ordering = ("scope", "name")


@admin.register(SupplierOrderReference)
class SupplierOrderReferenceAdmin(admin.ModelAdmin):
    list_display = ("purchase_order", "supplier", "reference", "status", "created_at")
    list_filter = ("status", "created_at")
    search_fields = ("reference",)
    readonly_fields = ("created_at", "updated_at", "created_by", "updated_by")
    ordering = ("-created_at",)