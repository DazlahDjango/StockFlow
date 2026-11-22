from django.db import models
from django.utils import timezone


class TimeStampedManager(models.Manager):
    def create_stamped(self, *, by=None, **kwargs):
        now = timezone.now()
        kwargs.setdefault("created_at", now)
        kwargs.setdefault("updated_at", now)
        if by is not None:
            kwargs.setdefault("created_by", by)
            kwargs.setdefault("updated_by", by)
        return self.create(**kwargs)

    def touch(self, *, by=None):
        payload = {"updated_at": timezone.now()}
        if by is not None:
            payload["updated_by"] = by
        return self.update(**payload)