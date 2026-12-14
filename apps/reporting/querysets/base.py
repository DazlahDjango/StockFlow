# apps/reporting/querysets/base.py
from django.db import models


class ReportQuerySet(models.QuerySet):
    def for_tenant(self, tenant):
        if tenant is None:
            return self.none()
        return self.filter(tenant=tenant)

    def for_scope(self, scope):
        if scope is None or getattr(scope, "tenant", None) is None:
            return self.none()
        queryset = self.for_tenant(scope.tenant)
        warehouse_ids = getattr(scope, "warehouse_ids", None)
        if warehouse_ids is not None:
            if not warehouse_ids:
                return queryset.none()
            if self.model._meta.get_field("warehouse") is not None:
                queryset = queryset.filter(warehouse_id__in=list(warehouse_ids))
        return queryset

    def alive(self):
        return self.filter(is_deleted=False)

    def deleted(self):
        return self.filter(is_deleted=True)

    def newest_first(self):
        return self.order_by("-created_at", "-id")

    def oldest_first(self):
        return self.order_by("created_at", "id")


class TenantScopedReportQuerySet(ReportQuerySet):
    def for_tenant(self, tenant):
        if tenant is None:
            return self.none()
        return self.filter(tenant=tenant)

    def for_scope(self, scope):
        if scope is None or getattr(scope, "tenant", None) is None:
            return self.none()
        queryset = self.for_tenant(scope.tenant)
        warehouse_ids = getattr(scope, "warehouse_ids", None)
        if warehouse_ids is not None:
            if not warehouse_ids:
                return queryset.none()
            field_names = {f.name for f in self.model._meta.get_fields()}
            if "warehouse" in field_names:
                queryset = queryset.filter(warehouse_id__in=list(warehouse_ids))
        return queryset


class WarehouseScopedReportQuerySet(TenantScopedReportQuerySet):
    def for_warehouse(self, warehouse):
        if warehouse is None:
            return self.none()
        return self.filter(warehouse=warehouse)

    def for_warehouses(self, warehouse_ids):
        if warehouse_ids is None:
            return self.none()
        if not warehouse_ids:
            return self.none()
        return self.filter(warehouse_id__in=list(warehouse_ids))


class SnapshotQuerySet(WarehouseScopedReportQuerySet):
    def for_snapshot_date(self, value):
        if value is None:
            return self.none()
        return self.filter(snapshot_date=value)

    def between(self, start_date, end_date):
        if start_date is None or end_date is None:
            return self.none()
        return self.filter(snapshot_date__gte=start_date, snapshot_date__lte=end_date)

    def for_kind(self, kind):
        if kind is None:
            return self.none()
        return self.filter(kind=kind)

    def for_granularity(self, granularity):
        if granularity is None:
            return self.none()
        return self.filter(granularity=granularity)

    def ordered_for_read(self):
        return self.order_by("snapshot_date", "warehouse_id", "id")


class AggregateQuerySet(WarehouseScopedReportQuerySet):
    def for_period_start(self, value):
        if value is None:
            return self.none()
        return self.filter(period_start=value)

    def between(self, start_date, end_date):
        if start_date is None or end_date is None:
            return self.none()
        return self.filter(period_start__gte=start_date, period_start__lte=end_date)

    def for_kind(self, kind):
        if kind is None:
            return self.none()
        return self.filter(kind=kind)

    def for_period_type(self, period_type):
        if period_type is None:
            return self.none()
        return self.filter(period_type=period_type)

    def ordered_for_read(self):
        return self.order_by("period_start", "warehouse_id", "id")


class ActivityFeedQuerySet(TenantScopedReportQuerySet):
    def for_source(self, source):
        if source is None:
            return self.none()
        return self.filter(source=source)

    def for_sources(self, sources):
        if not sources:
            return self.none()
        return self.filter(source__in=list(sources))

    def for_action(self, action):
        if action is None:
            return self.none()
        return self.filter(action=action)

    def for_target(self, target_type, target_id):
        if target_type is None or target_id is None:
            return self.none()
        return self.filter(target_type=target_type, target_id=str(target_id))

    def since(self, value):
        if value is None:
            return self.none()
        return self.filter(occurred_at__gte=value)

    def until(self, value):
        if value is None:
            return self.none()
        return self.filter(occurred_at__lte=value)

    def between(self, start, end):
        if start is None or end is None:
            return self.none()
        return self.filter(occurred_at__gte=start, occurred_at__lte=end)

    def ordered_for_read(self):
        return self.order_by("-occurred_at", "-id")


class ExportJobQuerySet(TenantScopedReportQuerySet):
    def for_status(self, status):
        if status is None:
            return self.none()
        return self.filter(status=status)

    def for_statuses(self, statuses):
        if not statuses:
            return self.none()
        return self.filter(status__in=list(statuses))

    def for_report_key(self, report_key):
        if report_key is None:
            return self.none()
        return self.filter(report_key=report_key)

    def for_requested_by(self, user):
        if user is None:
            return self.none()
        return self.filter(requested_by=user)

    def pending(self):
        return self.filter(status="pending")

    def running(self):
        return self.filter(status="running")

    def completed(self):
        return self.filter(status="completed")

    def failed(self):
        return self.filter(status="failed")

    def cancelled(self):
        return self.filter(status="cancelled")

    def terminal(self):
        return self.filter(status__in=["completed", "failed", "cancelled"])

    def expired(self, now=None):
        from django.utils import timezone
        if now is None:
            now = timezone.now()
        return self.filter(expires_at__lte=now)

    def ordered_for_read(self):
        return self.order_by("-created_at", "-id")


class SavedReportQuerySet(TenantScopedReportQuerySet):
    def for_visibility(self, visibility):
        if visibility is None:
            return self.none()
        return self.filter(visibility=visibility)

    def for_owner(self, user):
        if user is None:
            return self.none()
        return self.filter(owner=user)

    def for_report_key(self, report_key):
        if report_key is None:
            return self.none()
        return self.filter(report_key=report_key)

    def for_category(self, category):
        if category is None:
            return self.none()
        return self.filter(category=category)

    def shared_with_user(self, user):
        if user is None:
            return self.none()
        return self.filter(visibility="tenant")

    def accessible_by(self, user):
        if user is None:
            return self.none()
        return self.filter(models.Q(owner=user) | models.Q(visibility="tenant"))

    def ordered_for_read(self):
        return self.order_by("-created_at", "-id")


class SnapshotAggregateQuerySet(SnapshotQuerySet):
    def for_product(self, product):
        if product is None:
            return self.none()
        return self.filter(product=product)

    def for_products(self, product_ids):
        if not product_ids:
            return self.none()
        return self.filter(product_id__in=list(product_ids))

    def for_category(self, category):
        if category is None:
            return self.none()
        return self.filter(category=category)

    def for_categories(self, category_ids):
        if not category_ids:
            return self.none()
        return self.filter(category_id__in=list(category_ids))


class TenantSnapshotQuerySet(SnapshotQuerySet):
    pass


class TenantAggregateQuerySet(AggregateQuerySet):
    pass


class TenantActivityFeedQuerySet(ActivityFeedQuerySet):
    pass


class TenantExportJobQuerySet(ExportJobQuerySet):
    pass


class TenantSavedReportQuerySet(SavedReportQuerySet):
    pass