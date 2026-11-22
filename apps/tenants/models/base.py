from django.db import models
from django.utils import timezone


class TenantLifecycleMixin(models.Model):
    status = models.CharField(max_length=16, db_index=True)
    suspended_at = models.DateTimeField(null=True, blank=True)
    archived_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        abstract = True

    @property
    def is_active(self):
        return self.status == "active"

    @property
    def is_suspended(self):
        return self.status == "suspended"

    @property
    def is_archived(self):
        return self.status == "archived"

    def _apply_suspension(self):
        self.suspended_at = timezone.now()
        self.archived_at = None

    def _apply_archive(self):
        self.archived_at = timezone.now()

    def _apply_activation(self):
        self.suspended_at = None
        self.archived_at = None