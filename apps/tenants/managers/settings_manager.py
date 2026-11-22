from django.db import models

from apps.tenants.querysets import SettingsQuerySet


class SettingsManager(models.Manager.from_queryset(SettingsQuerySet)):
    use_in_migrations = True