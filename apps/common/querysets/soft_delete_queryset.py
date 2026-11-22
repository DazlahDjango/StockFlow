from django.db import models
from django.utils import timezone


class SoftDeleteQuerySet(models.QuerySet):
    def alive(self):
        return self.filter(is_deleted=False)

    def deleted(self):
        return self.filter(is_deleted=True)

    def soft_delete(self, *, by=None):
        now = timezone.now()
        return self.update(is_deleted=True, deleted_at=now, deleted_by=by)

    def restore(self):
        return self.update(is_deleted=False, deleted_at=None, deleted_by=None)