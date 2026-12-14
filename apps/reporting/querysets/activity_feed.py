# apps/reporting/querysets/activity_feed.py
from apps.reporting.querysets.base import ActivityFeedQuerySet, TenantActivityFeedQuerySet


class RecentActivityQuerySet(ActivityFeedQuerySet):
    def for_actor(self, actor):
        if actor is None:
            return self.none()
        return self.filter(actor=actor)

    def for_actors(self, actor_ids):
        if not actor_ids:
            return self.none()
        return self.filter(actor_id__in=list(actor_ids))

    def for_source_and_action(self, source, action):
        if source is None or action is None:
            return self.none()
        return self.filter(source=source, action=action)

    def visible_to(self, user):
        if user is None:
            return self.none()
        return self.filter(visible_to=user)

    def ordered_for_dashboard(self):
        return self.order_by("-occurred_at", "-id")


class AuditActivityQuerySet(ActivityFeedQuerySet):
    def for_target_type(self, target_type):
        if target_type is None:
            return self.none()
        return self.filter(target_type=target_type)

    def for_target_types(self, target_types):
        if not target_types:
            return self.none()
        return self.filter(target_type__in=list(target_types))


class RecentActivityTenantQuerySet(TenantActivityFeedQuerySet, RecentActivityQuerySet):
    pass


class AuditActivityTenantQuerySet(TenantActivityFeedQuerySet, AuditActivityQuerySet):
    pass