# apps/reporting/managers/activity_feed.py
from django.db import models

from apps.reporting.querysets.activity_feed import (
    AuditActivityQuerySet,
    AuditActivityTenantQuerySet,
    RecentActivityQuerySet,
    RecentActivityTenantQuerySet,
)


class RecentActivityManager(models.Manager.from_queryset(RecentActivityQuerySet)):
    def for_scope(self, scope):
        return self.get_queryset().for_scope(scope)

    def for_sources(self, sources):
        return self.get_queryset().for_sources(sources)

    def for_action(self, action):
        return self.get_queryset().for_action(action)


class RecentActivityTenantManager(models.Manager.from_queryset(RecentActivityTenantQuerySet)):
    def for_scope(self, scope):
        return self.get_queryset().for_scope(scope)

    def for_sources(self, sources):
        return self.get_queryset().for_sources(sources)

    def for_action(self, action):
        return self.get_queryset().for_action(action)


class AuditActivityManager(models.Manager.from_queryset(AuditActivityQuerySet)):
    def for_scope(self, scope):
        return self.get_queryset().for_scope(scope)

    def for_target_type(self, target_type):
        return self.get_queryset().for_target_type(target_type)


class AuditActivityTenantManager(models.Manager.from_queryset(AuditActivityTenantQuerySet)):
    def for_scope(self, scope):
        return self.get_queryset().for_scope(scope)

    def for_target_type(self, target_type):
        return self.get_queryset().for_target_type(target_type)