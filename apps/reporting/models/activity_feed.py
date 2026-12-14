# apps/reporting/models/activity_feed.py
from django.conf import settings
from django.db import models
from django.utils import timezone

from apps.common.models.tenant_scoped import TenantScopedModel
from apps.reporting.constants import (
    ACTIVITY_FEED_ACTION_MAX_LENGTH,
    ACTIVITY_FEED_TARGET_ID_MAX_LENGTH,
    ACTIVITY_FEED_TARGET_TYPE_MAX_LENGTH,
    ACTIVITY_SOURCE_CHOICES,
)
from apps.reporting.managers.activity_feed import (
    AuditActivityTenantManager,
    RecentActivityTenantManager,
)
from apps.reporting.validators import validate_activity_source


class ActivityFeedEntry(TenantScopedModel):
    source = models.CharField(max_length=32, choices=ACTIVITY_SOURCE_CHOICES, db_index=True, validators=[validate_activity_source])
    action = models.CharField(max_length=ACTIVITY_FEED_ACTION_MAX_LENGTH, db_index=True)
    target_type = models.CharField(max_length=ACTIVITY_FEED_TARGET_TYPE_MAX_LENGTH, db_index=True)
    target_id = models.CharField(max_length=ACTIVITY_FEED_TARGET_ID_MAX_LENGTH, db_index=True)
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="+", db_index=True)
    actor_label = models.CharField(max_length=150, blank=True, default="")
    warehouse = models.ForeignKey("warehouse.Warehouse", null=True, blank=True, on_delete=models.SET_NULL, related_name="+", db_index=True)
    occurred_at = models.DateTimeField(default=timezone.now, db_index=True)
    summary = models.CharField(max_length=255, blank=True, default="")
    metadata = models.JSONField(null=True, blank=True)
    source_event_id = models.CharField(max_length=64, blank=True, default="", db_index=True)
    is_read = models.BooleanField(default=False, db_index=True)
    read_at = models.DateTimeField(null=True, blank=True)

    objects = RecentActivityTenantManager()

    class Meta:
        verbose_name = "Activity Feed Entry"
        verbose_name_plural = "Activity Feed Entries"
        ordering = ["-occurred_at", "-id"]
        indexes = [
            models.Index(fields=["tenant", "occurred_at"]),
            models.Index(fields=["tenant", "source", "occurred_at"]),
            models.Index(fields=["tenant", "action", "occurred_at"]),
            models.Index(fields=["tenant", "target_type", "target_id"]),
            models.Index(fields=["tenant", "warehouse", "occurred_at"]),
            models.Index(fields=["tenant", "actor", "occurred_at"]),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=["tenant", "source", "source_event_id"],
                condition=models.Q(is_deleted=False) & ~models.Q(source_event_id=""),
                name="uniq_activity_feed_entry_per_tenant_source_event",
            ),
        ]

    def __str__(self):
        return f"{self.source}:{self.action}:{self.target_type}:{self.target_id}"


class AuditActivityEntry(TenantScopedModel):
    audit_event_id = models.CharField(max_length=64, db_index=True)
    source = models.CharField(max_length=32, choices=ACTIVITY_SOURCE_CHOICES, db_index=True, validators=[validate_activity_source])
    action = models.CharField(max_length=ACTIVITY_FEED_ACTION_MAX_LENGTH, db_index=True)
    target_type = models.CharField(max_length=ACTIVITY_FEED_TARGET_TYPE_MAX_LENGTH, db_index=True)
    target_id = models.CharField(max_length=ACTIVITY_FEED_TARGET_ID_MAX_LENGTH, db_index=True)
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="+", db_index=True)
    occurred_at = models.DateTimeField(db_index=True)
    summary = models.CharField(max_length=255, blank=True, default="")
    metadata = models.JSONField(null=True, blank=True)
    is_read = models.BooleanField(default=False, db_index=True)
    read_at = models.DateTimeField(null=True, blank=True)

    objects = AuditActivityTenantManager()

    class Meta:
        verbose_name = "Audit Activity Entry"
        verbose_name_plural = "Audit Activity Entries"
        ordering = ["-occurred_at", "-id"]
        indexes = [
            models.Index(fields=["tenant", "occurred_at"]),
            models.Index(fields=["tenant", "source", "occurred_at"]),
            models.Index(fields=["tenant", "target_type", "target_id"]),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=["tenant", "audit_event_id"],
                condition=models.Q(is_deleted=False),
                name="uniq_audit_activity_entry_per_tenant_audit_event",
            ),
        ]

    def __str__(self):
        return f"{self.source}:{self.audit_event_id}"