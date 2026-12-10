# apps/sales/models/sales_order.py

from django.db import models

from apps.common.models.tenant_scoped import TenantScopedModel
from apps.sales.constants import (
    SALES_EXTERNAL_REFERENCE_MAX_LENGTH,
    SALES_NOTES_MAX_LENGTH,
    SALES_ORDER_NUMBER_MAX_LENGTH,
    SALES_REASON_MAX_LENGTH,
    ApprovalStatus,
    DiscountType,
    PaymentTerms,
    ReservationPolicy,
    SalesOrderPriority,
    SalesOrderSource,
    SalesOrderStatus,
    ShippingMethod,
    TaxMode,
)
from apps.sales.managers.sales_order import SalesOrderManager
from apps.sales.querysets.sales_order import SalesOrderQuerySet


class SalesOrderAllObjectsManager(models.Manager.from_queryset(SalesOrderQuerySet)):
    pass


class SalesOrder(TenantScopedModel):
    order_number = models.CharField(max_length=SALES_ORDER_NUMBER_MAX_LENGTH, db_index=True)
    external_reference = models.CharField(max_length=SALES_EXTERNAL_REFERENCE_MAX_LENGTH, blank=True, default="", db_index=True)
    customer = models.ForeignKey("sales.Customer", null=True, blank=True, on_delete=models.PROTECT, related_name="orders", db_index=True)
    customer_name = models.CharField(max_length=255, blank=True, default="")
    customer_email = models.EmailField(max_length=254, blank=True, default="")
    customer_phone = models.CharField(max_length=32, blank=True, default="")
    warehouse = models.ForeignKey("warehouse.Warehouse", null=True, blank=True, on_delete=models.PROTECT, related_name="sales_orders", db_index=True)
    status = models.CharField(max_length=32, choices=SalesOrderStatus.choices, default=SalesOrderStatus.DRAFT, db_index=True)
    priority = models.CharField(max_length=16, choices=SalesOrderPriority.choices, default=SalesOrderPriority.NORMAL, db_index=True)
    source = models.CharField(max_length=16, choices=SalesOrderSource.choices, default=SalesOrderSource.MANUAL, db_index=True)
    approval_status = models.CharField(max_length=16, choices=ApprovalStatus.choices, default=ApprovalStatus.NOT_REQUIRED, db_index=True)
    reservation_policy = models.CharField(max_length=16, choices=ReservationPolicy.choices, default=ReservationPolicy.ON_CONFIRM)
    payment_terms = models.CharField(max_length=32, choices=PaymentTerms.choices, default=PaymentTerms.NET_30)
    shipping_method = models.CharField(max_length=32, choices=ShippingMethod.choices, default=ShippingMethod.STANDARD)
    tax_mode = models.CharField(max_length=16, choices=TaxMode.choices, default=TaxMode.EXCLUSIVE)
    discount_type = models.CharField(max_length=16, choices=DiscountType.choices, default=DiscountType.NONE)
    currency = models.CharField(max_length=3, default="USD")
    exchange_rate = models.DecimalField(max_digits=18, decimal_places=6, default=1)
    subtotal = models.DecimalField(max_digits=18, decimal_places=2, default=0)
    discount_amount = models.DecimalField(max_digits=18, decimal_places=2, default=0)
    discount_percent = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    tax_amount = models.DecimalField(max_digits=18, decimal_places=2, default=0)
    shipping_amount = models.DecimalField(max_digits=18, decimal_places=2, default=0)
    total_amount = models.DecimalField(max_digits=18, decimal_places=2, default=0)
    paid_amount = models.DecimalField(max_digits=18, decimal_places=2, default=0)
    balance_due = models.DecimalField(max_digits=18, decimal_places=2, default=0)
    total_ordered_quantity = models.DecimalField(max_digits=18, decimal_places=3, default=0)
    total_fulfilled_quantity = models.DecimalField(max_digits=18, decimal_places=3, default=0)
    total_dispatched_quantity = models.DecimalField(max_digits=18, decimal_places=3, default=0)
    total_returned_quantity = models.DecimalField(max_digits=18, decimal_places=3, default=0)
    expected_dispatch_at = models.DateTimeField(null=True, blank=True, db_index=True)
    confirmed_at = models.DateTimeField(null=True, blank=True)
    fulfilled_at = models.DateTimeField(null=True, blank=True)
    dispatched_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    cancelled_at = models.DateTimeField(null=True, blank=True)
    expires_at = models.DateTimeField(null=True, blank=True, db_index=True)
    cancellation_reason = models.CharField(max_length=SALES_REASON_MAX_LENGTH, blank=True, default="")
    cancellation_reason_code = models.CharField(max_length=32, blank=True, default="")
    hold_reason = models.CharField(max_length=SALES_REASON_MAX_LENGTH, blank=True, default="")
    shipping_address = models.JSONField(default=dict, blank=True)
    billing_address = models.JSONField(default=dict, blank=True)
    contact_info = models.JSONField(default=dict, blank=True)
    notes = models.TextField(max_length=SALES_NOTES_MAX_LENGTH, blank=True, default="")
    internal_notes = models.TextField(blank=True, default="")
    tags = models.JSONField(default=list, blank=True)
    metadata = models.JSONField(default=dict, blank=True)
    idempotency_key = models.CharField(max_length=128, blank=True, default="", db_index=True)
    version = models.PositiveIntegerField(default=1)
    approved_by = models.ForeignKey("accounts.User", null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    approved_at = models.DateTimeField(null=True, blank=True)
    assigned_to = models.ForeignKey("accounts.User", null=True, blank=True, on_delete=models.SET_NULL, related_name="+")

    objects = SalesOrderManager()
    all_objects = SalesOrderAllObjectsManager()

    class Meta:
        db_table = "sales_order"
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(fields=["tenant", "order_number"], condition=models.Q(is_deleted=False), name="uniq_sales_order_number_tenant"),
            models.UniqueConstraint(fields=["tenant", "idempotency_key"], condition=models.Q(idempotency_key__gt="", is_deleted=False), name="uniq_sales_order_idempotency_tenant"),
            models.CheckConstraint(condition=models.Q(total_amount__gte=0), name="sales_order_total_non_negative"),
            models.CheckConstraint(condition=models.Q(balance_due__gte=0), name="sales_order_balance_non_negative"),
        ]
        indexes = [
            models.Index(fields=["tenant", "order_number"]),
            models.Index(fields=["tenant", "status"]),
            models.Index(fields=["tenant", "customer"]),
            models.Index(fields=["tenant", "warehouse"]),
            models.Index(fields=["tenant", "priority"]),
            models.Index(fields=["tenant", "expected_dispatch_at"]),
            models.Index(fields=["tenant", "expires_at"]),
            models.Index(fields=["tenant", "created_at"]),
        ]

    def __str__(self):
        return f"{self.order_number}:{self.status}"