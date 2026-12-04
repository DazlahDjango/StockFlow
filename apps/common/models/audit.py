from django.conf import settings
from django.db import models
from apps.common.constants import AUDIT_ACTOR_IP_MAX_LENGTH, AUDIT_ACTION_MAX_LENGTH, AUDIT_TARGET_TYPE_MAX_LENGTH, AUDIT_USER_AGENT_MAX_LENGTH, AuditAction


class ImmutableAuditEventManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset()

    def update(self, **kwargs):
        raise NotImplementedError("Audit events are immutable.")

    def delete(self):
        raise NotImplementedError("Audit events cannot be deleted via the manager.")


class AuditEvent(models.Model):
    tenant = models.ForeignKey("tenants.Tenant", null=True, blank=True, on_delete=models.PROTECT, related_name="+", db_index=True)
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="+", db_index=True)
    action = models.CharField(max_length=AUDIT_ACTION_MAX_LENGTH, choices=AuditAction.choices, db_index=True)
    target_type = models.CharField(max_length=AUDIT_TARGET_TYPE_MAX_LENGTH, db_index=True)
    target_id = models.CharField(max_length=64, db_index=True)
    before = models.JSONField(null=True, blank=True)
    after = models.JSONField(null=True, blank=True)
    metadata = models.JSONField(null=True, blank=True)
    actor_ip = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.CharField(max_length=AUDIT_USER_AGENT_MAX_LENGTH, blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    objects = ImmutableAuditEventManager()

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["tenant", "target_type", "target_id"]),
            models.Index(fields=["tenant", "action", "created_at"]),
            models.Index(fields=["tenant", "actor", "created_at"]),
            models.Index(fields=["actor", "created_at"]),
        ]

    def save(self, *args, **kwargs):
        if self.pk is not None:
            raise NotImplementedError("Audit events are immutable.")
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise NotImplementedError("Audit events cannot be deleted individually.")

    def __str__(self):
        return f"{self.action}:{self.target_type}:{self.target_id}"