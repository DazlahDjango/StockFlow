from apps.warehouse.querysets.base import WarehouseRootQuerySet


class WarehouseQuerySet(WarehouseRootQuerySet):
    def with_counts(self):
        from django.db.models import Count
        return self.annotate(location_count=Count("locations", distinct=True), assignment_count=Count("assignments", distinct=True))

    def with_settings(self):
        return self.select_related("settings")

    def detailed(self):
        return self.select_related("settings", "created_by", "updated_by")

    def for_owner(self, user):
        if user is None:
            return self.none()
        return self.filter(created_by=user)

    def for_assigned_user(self, user):
        if user is None:
            return self.none()
        return self.filter(assignments__user=user, assignments__status="active", assignments__is_deleted=False).distinct()