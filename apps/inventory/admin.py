from django.contrib import admin

from apps.inventory.models import MovementReference, StockAdjustment, StockAdjustmentLine, StockBalance, StockCount, StockCountLine, StockMovement, StockMovementReason, StockReservation, StockTransfer, StockTransferLine

__all__ = ["StockMovementReasonAdmin", "StockMovementAdmin", "StockBalanceAdmin", "StockReservationAdmin", "StockTransferAdmin", "StockTransferLineAdmin", "StockAdjustmentAdmin", "StockAdjustmentLineAdmin", "StockCountAdmin", "StockCountLineAdmin", "MovementReferenceAdmin"]


@admin.register(StockMovementReason)
class StockMovementReasonAdmin(admin.ModelAdmin):
    list_display = ("code", "label", "movement_type", "tenant", "is_system", "is_active")
    list_filter = ("tenant", "movement_type", "is_system", "is_active")
    search_fields = ("code", "label")
    readonly_fields = ("created_at", "updated_at", "created_by", "updated_by", "deleted_at", "deleted_by")

    def get_queryset(self, request):
        return self.model.all_objects.all()


@admin.register(StockMovement)
class StockMovementAdmin(admin.ModelAdmin):
    list_display = ("movement_type", "direction", "quantity", "product", "warehouse", "tenant", "occurred_at")
    list_filter = ("tenant", "movement_type", "direction", "reference_type")
    search_fields = ("reference_id", "idempotency_key")
    readonly_fields = [f.name for f in StockMovement._meta.concrete_fields]

    def get_queryset(self, request):
        return self.model.all_objects.all()

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(StockBalance)
class StockBalanceAdmin(admin.ModelAdmin):
    list_display = ("product", "warehouse", "tenant", "quantity_on_hand", "quantity_reserved")
    list_filter = ("tenant", "warehouse")
    search_fields = ("product__name",)
    readonly_fields = ("created_at", "updated_at", "created_by", "updated_by", "deleted_at", "deleted_by", "last_movement")

    def get_queryset(self, request):
        return self.model.all_objects.all()


@admin.register(StockReservation)
class StockReservationAdmin(admin.ModelAdmin):
    list_display = ("product", "warehouse", "tenant", "quantity", "status", "reference_type", "reference_id", "expires_at")
    list_filter = ("tenant", "status", "reference_type")
    search_fields = ("reference_id",)
    readonly_fields = ("created_at", "updated_at", "created_by", "updated_by", "deleted_at", "deleted_by", "committed_movement")

    def get_queryset(self, request):
        return self.model.all_objects.all()


class StockTransferLineInline(admin.TabularInline):
    model = StockTransferLine
    extra = 0
    readonly_fields = ("created_at", "updated_at", "created_by", "updated_by", "deleted_at", "deleted_by")


@admin.register(StockTransfer)
class StockTransferAdmin(admin.ModelAdmin):
    list_display = ("source_warehouse", "destination_warehouse", "tenant", "status", "completed_at")
    list_filter = ("tenant", "status")
    search_fields = ("source_warehouse__name", "destination_warehouse__name")
    readonly_fields = ("created_at", "updated_at", "created_by", "updated_by", "deleted_at", "deleted_by")
    inlines = [StockTransferLineInline]

    def get_queryset(self, request):
        return self.model.all_objects.all()


@admin.register(StockTransferLine)
class StockTransferLineAdmin(admin.ModelAdmin):
    list_display = ("transfer", "product", "quantity", "tenant")
    list_filter = ("tenant",)
    readonly_fields = ("created_at", "updated_at", "created_by", "updated_by", "deleted_at", "deleted_by")

    def get_queryset(self, request):
        return self.model.all_objects.all()


class StockAdjustmentLineInline(admin.TabularInline):
    model = StockAdjustmentLine
    extra = 0
    readonly_fields = ("created_at", "updated_at", "created_by", "updated_by", "deleted_at", "deleted_by", "applied_movement")


@admin.register(StockAdjustment)
class StockAdjustmentAdmin(admin.ModelAdmin):
    list_display = ("warehouse", "tenant", "reason", "status", "posted_at")
    list_filter = ("tenant", "status")
    readonly_fields = ("created_at", "updated_at", "created_by", "updated_by", "deleted_at", "deleted_by")
    inlines = [StockAdjustmentLineInline]

    def get_queryset(self, request):
        return self.model.all_objects.all()


@admin.register(StockAdjustmentLine)
class StockAdjustmentLineAdmin(admin.ModelAdmin):
    list_display = ("adjustment", "product", "quantity", "book_quantity", "tenant")
    list_filter = ("tenant",)
    readonly_fields = ("created_at", "updated_at", "created_by", "updated_by", "deleted_at", "deleted_by", "applied_movement")

    def get_queryset(self, request):
        return self.model.all_objects.all()


class StockCountLineInline(admin.TabularInline):
    model = StockCountLine
    extra = 0
    readonly_fields = ("created_at", "updated_at", "created_by", "updated_by", "deleted_at", "deleted_by", "applied_movement")


@admin.register(StockCount)
class StockCountAdmin(admin.ModelAdmin):
    list_display = ("warehouse", "tenant", "status", "opened_at", "posted_at")
    list_filter = ("tenant", "status")
    readonly_fields = ("created_at", "updated_at", "created_by", "updated_by", "deleted_at", "deleted_by")
    inlines = [StockCountLineInline]

    def get_queryset(self, request):
        return self.model.all_objects.all()


@admin.register(StockCountLine)
class StockCountLineAdmin(admin.ModelAdmin):
    list_display = ("count", "product", "book_quantity", "counted_quantity", "variance", "tenant")
    list_filter = ("tenant",)
    readonly_fields = ("created_at", "updated_at", "created_by", "updated_by", "deleted_at", "deleted_by", "applied_movement")

    def get_queryset(self, request):
        return self.model.all_objects.all()


@admin.register(MovementReference)
class MovementReferenceAdmin(admin.ModelAdmin):
    list_display = ("idempotency_key", "reference_type", "reference_id", "tenant", "claimed_at")
    list_filter = ("tenant", "reference_type")
    search_fields = ("idempotency_key", "reference_id")
    readonly_fields = [f.name for f in MovementReference._meta.concrete_fields]

    def get_queryset(self, request):
        return self.model.all_objects.all()

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False