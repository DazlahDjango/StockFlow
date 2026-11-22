from django.contrib import admin

from apps.common.models import AuditEvent


@admin.register(AuditEvent)
class AuditEventAdmin(admin.ModelAdmin):
    list_display = ("created_at", "action", "target_type", "target_id", "actor", "tenant")
    list_filter = ("action", "target_type")
    search_fields = ("target_type", "target_id", "actor__email", "tenant__slug")
    date_hierarchy = "created_at"
    ordering = ("-created_at",)
    readonly_fields = ("tenant", "actor", "action", "target_type", "target_id", "before", "after", "metadata", "actor_ip", "user_agent", "created_at")

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False