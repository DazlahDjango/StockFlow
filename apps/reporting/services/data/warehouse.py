# apps/reporting/services/data/warehouse.py
from datetime import timedelta

from django.db.models import Count, Q, Sum
from django.utils import timezone

from apps.reporting.services.data._common import date_bounds, tenant_or_none

__all__ = [
    "get_warehouses",
    "get_warehouses_by_status",
    "get_warehouses_by_type",
    "get_warehouses_by_visibility",
    "get_active_warehouses",
    "get_draft_warehouses",
    "get_suspended_warehouses",
    "get_archived_warehouses",
    "get_warehouses_without_locations",
    "get_warehouses_without_assignments",
    "get_recent_warehouses",
    "get_warehouses_summary",
    "get_locations",
    "get_locations_by_status",
    "get_locations_by_type",
    "get_locations_by_warehouse",
    "get_root_locations",
    "get_leaf_locations",
    "get_blocked_locations",
    "get_default_locations",
    "get_locations_without_children",
    "get_locations_summary",
    "get_location_tree_summary",
    "get_assignments",
    "get_assignments_by_status",
    "get_assignments_by_role",
    "get_assignments_by_warehouse",
    "get_active_assignments",
    "get_suspended_assignments",
    "get_revoked_assignments",
    "get_assignments_for_user",
    "get_users_without_assignment",
    "get_warehouses_without_manager",
    "get_assignments_summary",
    "get_capacities",
    "get_capacities_by_unit",
    "get_warehouse_level_capacities",
    "get_location_level_capacities",
    "get_enabled_capacities",
    "get_disabled_capacities",
    "get_capacity_utilization",
    "get_capacities_summary",
    "get_warehouse_settings",
    "get_settings_with_negative_stock_allowed",
    "get_settings_requiring_location",
    "get_settings_requiring_bin",
    "get_settings_requiring_assignment",
    "get_settings_by_capacity_enforcement",
    "get_settings_by_code_strategy",
    "get_settings_with_custom_labels",
    "get_settings_with_custom_units",
    "get_settings_summary",
    "get_warehouse_audit_events",
    "get_warehouse_audit_events_for_target",
    "get_warehouse_lifecycle_events",
    "get_location_events",
    "get_assignment_events",
    "get_capacity_events",
    "get_settings_events",
    "get_warehouse_activity_feed",
    "get_warehouse_audit_summary",
]


def _warehouse_ids(scope):
    raw = getattr(scope, "warehouse_ids", None)
    if raw is None:
        return None
    return list(raw)


def _warehouse_qs(scope):
    from apps.warehouse.models import Warehouse
    tenant = tenant_or_none(scope)
    if tenant is None:
        return Warehouse.objects.none()
    qs = Warehouse.objects.for_tenant(tenant).filter(is_deleted=False)
    ids = _warehouse_ids(scope)
    if ids is not None:
        if not ids:
            return qs.none()
        qs = qs.filter(id__in=ids)
    return qs


def _location_qs(scope):
    from apps.warehouse.models import Location
    tenant = tenant_or_none(scope)
    if tenant is None:
        return Location.objects.none()
    qs = Location.objects.for_tenant(tenant).filter(is_deleted=False)
    ids = _warehouse_ids(scope)
    if ids is not None:
        if not ids:
            return qs.none()
        qs = qs.filter(warehouse_id__in=ids)
    return qs


def _assignment_qs(scope):
    from apps.warehouse.models import UserWarehouseAssignment
    tenant = tenant_or_none(scope)
    if tenant is None:
        return UserWarehouseAssignment.objects.none()
    qs = UserWarehouseAssignment.objects.for_tenant(tenant).filter(is_deleted=False)
    ids = _warehouse_ids(scope)
    if ids is not None:
        if not ids:
            return qs.none()
        qs = qs.filter(warehouse_id__in=ids)
    return qs


def _settings_qs(scope):
    from apps.warehouse.models import WarehouseSettings
    tenant = tenant_or_none(scope)
    if tenant is None:
        return WarehouseSettings.objects.none()
    qs = WarehouseSettings.objects.for_tenant(tenant).filter(is_deleted=False)
    ids = _warehouse_ids(scope)
    if ids is not None:
        if not ids:
            return qs.none()
        qs = qs.filter(warehouse_id__in=ids)
    return qs


def _audit_qs(scope):
    from apps.common.models import AuditEvent
    tenant = tenant_or_none(scope)
    if tenant is None:
        return AuditEvent.objects.none()
    qs = AuditEvent.objects.filter(tenant=tenant, target_type__startswith="warehouse.")
    ids = _warehouse_ids(scope)
    if ids is not None:
        if not ids:
            return qs.none()
        id_strings = [str(i) for i in ids]
        qs = qs.filter(metadata__warehouse_id__in=id_strings)
    return qs


def get_warehouses(scope, *, status=None, warehouse_type=None, visibility=None):
    qs = _warehouse_qs(scope)
    if status: qs = qs.filter(status=status)
    if warehouse_type: qs = qs.filter(warehouse_type=warehouse_type)
    if visibility: qs = qs.filter(visibility=visibility)
    return qs.order_by("created_at", "id")


def get_warehouses_by_status(scope):
    return list(_warehouse_qs(scope).values("status").annotate(count=Count("id")).order_by("status"))


def get_warehouses_by_type(scope):
    return list(_warehouse_qs(scope).values("warehouse_type").annotate(count=Count("id")).order_by("warehouse_type"))


def get_warehouses_by_visibility(scope):
    return list(_warehouse_qs(scope).values("visibility").annotate(count=Count("id")).order_by("visibility"))


def get_active_warehouses(scope):
    from apps.warehouse.constants import WarehouseStatus
    return _warehouse_qs(scope).filter(status=WarehouseStatus.ACTIVE).order_by("name")


def get_draft_warehouses(scope):
    from apps.warehouse.constants import WarehouseStatus
    return _warehouse_qs(scope).filter(status=WarehouseStatus.DRAFT).order_by("-created_at")


def get_suspended_warehouses(scope):
    from apps.warehouse.constants import WarehouseStatus
    return _warehouse_qs(scope).filter(status=WarehouseStatus.SUSPENDED).order_by("-updated_at")


def get_archived_warehouses(scope):
    from apps.warehouse.constants import WarehouseStatus
    return _warehouse_qs(scope).filter(status=WarehouseStatus.ARCHIVED).order_by("-updated_at")


def get_warehouses_without_locations(scope):
    return _warehouse_qs(scope).annotate(location_count=Count("locations")).filter(location_count=0).order_by("created_at")


def get_warehouses_without_assignments(scope):
    return _warehouse_qs(scope).annotate(assignment_count=Count("assignments")).filter(assignment_count=0).order_by("created_at")


def get_recent_warehouses(scope, *, days=30):
    start, end = date_bounds(scope, days=days)
    return _warehouse_qs(scope).filter(created_at__gte=start, created_at__lte=end).order_by("-created_at")


def get_warehouses_summary(scope):
    from apps.warehouse.constants import WarehouseStatus
    start, end = date_bounds(scope, days=30)
    qs = _warehouse_qs(scope)
    agg = qs.aggregate(
        total=Count("id"),
        draft=Count("id", filter=Q(status=WarehouseStatus.DRAFT)),
        active=Count("id", filter=Q(status=WarehouseStatus.ACTIVE)),
        inactive=Count("id", filter=Q(status=WarehouseStatus.INACTIVE)),
        suspended=Count("id", filter=Q(status=WarehouseStatus.SUSPENDED)),
        archived=Count("id", filter=Q(status=WarehouseStatus.ARCHIVED)),
        recently_created=Count("id", filter=Q(created_at__gte=start, created_at__lte=end)),
    )
    return {k: (v or 0) for k, v in agg.items()}


def get_locations(scope, *, status=None, location_type=None, parent_id=None, is_leaf=None):
    qs = _location_qs(scope)
    if status: qs = qs.filter(status=status)
    if location_type: qs = qs.filter(location_type=location_type)
    if parent_id: qs = qs.filter(parent_id=parent_id)
    if is_leaf is not None:
        qs = qs.annotate(children_count=Count("children"))
        qs = qs.filter(children_count=0) if is_leaf else qs.filter(children_count__gt=0)
    return qs.order_by("path", "code")


def get_locations_by_status(scope):
    return list(_location_qs(scope).values("status").annotate(count=Count("id")).order_by("status"))


def get_locations_by_type(scope):
    return list(_location_qs(scope).values("location_type").annotate(count=Count("id")).order_by("location_type"))


def get_locations_by_warehouse(scope):
    return list(_location_qs(scope).values("warehouse_id", "warehouse__name").annotate(count=Count("id")).order_by("-count"))


def get_root_locations(scope):
    return _location_qs(scope).filter(parent__isnull=True).order_by("warehouse_id", "code")


def get_leaf_locations(scope):
    return _location_qs(scope).annotate(children_count=Count("children")).filter(children_count=0).order_by("warehouse_id", "path")


def get_blocked_locations(scope):
    from apps.warehouse.constants import LocationStatus
    return _location_qs(scope).filter(status=LocationStatus.BLOCKED).order_by("-updated_at")


def get_default_locations(scope):
    return _location_qs(scope).filter(Q(is_default_receiving=True) | Q(is_default_dispatch=True) | Q(is_default_returns=True) | Q(is_default_quarantine=True)).order_by("warehouse_id")


def get_locations_without_children(scope):
    return get_leaf_locations(scope)


def get_locations_summary(scope):
    from apps.warehouse.constants import LocationStatus
    qs = _location_qs(scope)
    agg = qs.aggregate(
        total=Count("id"),
        active=Count("id", filter=Q(status=LocationStatus.ACTIVE)),
        inactive=Count("id", filter=Q(status=LocationStatus.INACTIVE)),
        blocked=Count("id", filter=Q(status=LocationStatus.BLOCKED)),
        archived=Count("id", filter=Q(status=LocationStatus.ARCHIVED)),
        roots=Count("id", filter=Q(parent__isnull=True)),
    )
    return {k: (v or 0) for k, v in agg.items()}


def get_location_tree_summary(scope, *, max_depth=2):
    qs = _location_qs(scope).filter(parent__isnull=True).order_by("warehouse_id", "code")
    return [
        {
            "warehouse_id": str(loc.warehouse_id),
            "location_id": str(loc.id),
            "code": loc.code,
            "name": loc.name,
            "location_type": loc.location_type,
            "status": loc.status,
            "child_count": loc.children.filter(is_deleted=False).count() if max_depth >= 1 else 0,
        }
        for loc in qs
    ]


def get_assignments(scope, *, status=None, role=None, user_id=None, warehouse_id=None):
    qs = _assignment_qs(scope)
    if status: qs = qs.filter(status=status)
    if role: qs = qs.filter(role=role)
    if user_id: qs = qs.filter(user_id=user_id)
    if warehouse_id: qs = qs.filter(warehouse_id=warehouse_id)
    return qs.order_by("-created_at", "id")


def get_assignments_by_status(scope):
    return list(_assignment_qs(scope).values("status").annotate(count=Count("id")).order_by("status"))


def get_assignments_by_role(scope):
    return list(_assignment_qs(scope).values("role").annotate(count=Count("id")).order_by("role"))


def get_assignments_by_warehouse(scope):
    return list(_assignment_qs(scope).values("warehouse_id", "warehouse__name").annotate(count=Count("id")).order_by("-count"))


def get_active_assignments(scope):
    from apps.warehouse.constants import AssignmentStatus
    return _assignment_qs(scope).filter(status=AssignmentStatus.ACTIVE).order_by("warehouse_id", "user_id")


def get_suspended_assignments(scope):
    from apps.warehouse.constants import AssignmentStatus
    return _assignment_qs(scope).filter(status=AssignmentStatus.SUSPENDED).order_by("-updated_at")


def get_revoked_assignments(scope):
    from apps.warehouse.constants import AssignmentStatus
    return _assignment_qs(scope).filter(status=AssignmentStatus.REVOKED).order_by("-updated_at")


def get_assignments_for_user(scope, *, user_id):
    return get_assignments(scope, user_id=user_id).order_by("warehouse_id")


def get_users_without_assignment(scope):
    from apps.accounts.models import User
    from apps.warehouse.constants import AssignmentStatus
    tenant = tenant_or_none(scope)
    if tenant is None:
        return User.objects.none()
    assigned = _assignment_qs(scope).filter(status=AssignmentStatus.ACTIVE).values_list("user_id", flat=True)
    return User.objects.for_tenant(tenant).exclude(id__in=assigned).order_by("created_at")


def get_warehouses_without_manager(scope):
    from apps.warehouse.constants import AssignmentStatus
    managed = _assignment_qs(scope).filter(status=AssignmentStatus.ACTIVE, role="manager").values_list("warehouse_id", flat=True)
    return _warehouse_qs(scope).exclude(id__in=managed).order_by("name")


def get_assignments_summary(scope):
    from apps.warehouse.constants import AssignmentStatus
    start, end = date_bounds(scope, days=30)
    qs = _assignment_qs(scope)
    agg = qs.aggregate(
        total=Count("id"),
        active=Count("id", filter=Q(status=AssignmentStatus.ACTIVE)),
        suspended=Count("id", filter=Q(status=AssignmentStatus.SUSPENDED)),
        revoked=Count("id", filter=Q(status=AssignmentStatus.REVOKED)),
        created_last_period=Count("id", filter=Q(created_at__gte=start, created_at__lte=end)),
        revoked_last_period=Count("id", filter=Q(status=AssignmentStatus.REVOKED, updated_at__gte=start, updated_at__lte=end)),
    )
    return {k: (v or 0) for k, v in agg.items()}


def _capacity_classes():
    from apps.warehouse.models import WarehouseCapacity, LocationCapacity
    return WarehouseCapacity, LocationCapacity


def _capacity_filters(scope, model, *, unit=None, is_enabled=None):
    tenant = tenant_or_none(scope)
    qs = model.objects.filter(tenant=tenant, is_deleted=False)
    ids = _warehouse_ids(scope)
    if ids is not None:
        if not ids:
            return qs.none()
        qs = qs.filter(warehouse_id__in=ids)
    if unit: qs = qs.filter(unit=unit)
    if is_enabled is not None: qs = qs.filter(is_enabled=is_enabled)
    return qs


def get_capacities(scope, *, unit=None, is_enabled=None, location_level=None):
    tenant = tenant_or_none(scope)
    if tenant is None:
        return []
    WarehouseCapacity, LocationCapacity = _capacity_classes()
    results = []
    if location_level is None or location_level is False:
        results.extend(_capacity_filters(scope, WarehouseCapacity, unit=unit, is_enabled=is_enabled).order_by("-created_at"))
    if location_level is None or location_level is True:
        results.extend(_capacity_filters(scope, LocationCapacity, unit=unit, is_enabled=is_enabled).order_by("-created_at"))
    return results


def get_capacities_by_unit(scope):
    tenant = tenant_or_none(scope)
    if tenant is None:
        return []
    WarehouseCapacity, LocationCapacity = _capacity_classes()
    wqs = _capacity_filters(scope, WarehouseCapacity)
    lqs = _capacity_filters(scope, LocationCapacity)
    return {
        "warehouse_level": list(wqs.values("unit").annotate(count=Count("id"), total_capacity=Sum("capacity")).order_by("unit")),
        "location_level": list(lqs.values("unit").annotate(count=Count("id"), total_capacity=Sum("capacity")).order_by("unit")),
    }


def get_warehouse_level_capacities(scope):
    WarehouseCapacity, _ = _capacity_classes()
    return _capacity_filters(scope, WarehouseCapacity).order_by("warehouse_id", "-created_at")


def get_location_level_capacities(scope):
    _, LocationCapacity = _capacity_classes()
    return _capacity_filters(scope, LocationCapacity).order_by("warehouse_id", "location_id")


def get_enabled_capacities(scope):
    return get_capacities(scope, is_enabled=True)


def get_disabled_capacities(scope):
    return get_capacities(scope, is_enabled=False)


def _utilization_rows(queryset, scope_name):
    rows = []
    for cap in queryset:
        capacity = float(cap.capacity) if cap.capacity is not None else 0.0
        used = float(cap.used) if getattr(cap, "used", None) is not None else 0.0
        rows.append({
            "scope": scope_name,
            "warehouse_id": str(cap.warehouse_id),
            "location_id": str(cap.location_id) if getattr(cap, "location_id", None) else None,
            "unit": cap.unit,
            "capacity": capacity,
            "used": used,
            "utilization_pct": round((used / capacity) * 100, 2) if capacity else None,
        })
    return rows


def get_capacity_utilization(scope):
    tenant = tenant_or_none(scope)
    if tenant is None:
        return []
    WarehouseCapacity, LocationCapacity = _capacity_classes()
    rows = []
    rows.extend(_utilization_rows(_capacity_filters(scope, WarehouseCapacity, is_enabled=True), "warehouse"))
    rows.extend(_utilization_rows(_capacity_filters(scope, LocationCapacity, is_enabled=True), "location"))
    return rows


def get_capacities_summary(scope):
    tenant = tenant_or_none(scope)
    if tenant is None:
        return {"warehouse_level": 0, "location_level": 0, "enabled": 0, "disabled": 0}
    WarehouseCapacity, LocationCapacity = _capacity_classes()
    wqs = _capacity_filters(scope, WarehouseCapacity)
    lqs = _capacity_filters(scope, LocationCapacity)
    return {
        "warehouse_level": wqs.count(),
        "location_level": lqs.count(),
        "enabled": wqs.filter(is_enabled=True).count() + lqs.filter(is_enabled=True).count(),
        "disabled": wqs.filter(is_enabled=False).count() + lqs.filter(is_enabled=False).count(),
    }


def get_warehouse_settings(scope):
    return _settings_qs(scope).order_by("warehouse_id", "id")


def get_settings_with_negative_stock_allowed(scope):
    return _settings_qs(scope).filter(allow_negative_stock=True).order_by("warehouse_id")


def get_settings_requiring_location(scope):
    return _settings_qs(scope).filter(require_location_on_movement=True).order_by("warehouse_id")


def get_settings_requiring_bin(scope):
    return _settings_qs(scope).filter(require_bin_on_movement=True).order_by("warehouse_id")


def get_settings_requiring_assignment(scope):
    return _settings_qs(scope).filter(require_assignment_for_operations=True).order_by("warehouse_id")


def get_settings_by_capacity_enforcement(scope):
    return list(_settings_qs(scope).values("location_capacity_enforcement").annotate(count=Count("id")).order_by("location_capacity_enforcement"))


def get_settings_by_code_strategy(scope):
    return list(_settings_qs(scope).values("code_strategy").annotate(count=Count("id")).order_by("code_strategy"))


def get_settings_with_custom_labels(scope):
    return _settings_qs(scope).exclude(Q(custom_labels__isnull=True) | Q(custom_labels={})).order_by("warehouse_id")


def get_settings_with_custom_units(scope):
    return _settings_qs(scope).exclude(Q(custom_units__isnull=True) | Q(custom_units={})).order_by("warehouse_id")


def get_settings_summary(scope):
    qs = _settings_qs(scope)
    agg = qs.aggregate(
        total=Count("id"),
        negative_stock_allowed=Count("id", filter=Q(allow_negative_stock=True)),
        require_location_on_movement=Count("id", filter=Q(require_location_on_movement=True)),
        require_bin_on_movement=Count("id", filter=Q(require_bin_on_movement=True)),
        require_assignment_for_operations=Count("id", filter=Q(require_assignment_for_operations=True)),
    )
    return {k: (v or 0) for k, v in agg.items()}


def get_warehouse_audit_events(scope, *, action=None, actor_id=None, target_type=None, since=None):
    qs = _audit_qs(scope)
    if action: qs = qs.filter(action=action)
    if actor_id: qs = qs.filter(actor_id=actor_id)
    if target_type: qs = qs.filter(target_type=target_type)
    if since: qs = qs.filter(created_at__gte=since)
    return qs.order_by("-created_at", "-id")


def get_warehouse_audit_events_for_target(scope, *, target_type, target_id):
    return _audit_qs(scope).filter(target_type=target_type, target_id=str(target_id)).order_by("-created_at", "-id")


def get_warehouse_lifecycle_events(scope, *, days=30):
    start, end = date_bounds(scope, days=days)
    actions = ["warehouse.created", "warehouse.updated", "warehouse.activated", "warehouse.suspended", "warehouse.archived", "warehouse.restored", "warehouse.soft_deleted", "warehouse.status_changed"]
    return _audit_qs(scope).filter(action__in=actions, created_at__gte=start, created_at__lte=end).order_by("-created_at", "-id")


def get_location_events(scope, *, days=30):
    start, end = date_bounds(scope, days=days)
    actions = ["location.created", "location.updated", "location.moved", "location.archived", "location.blocked", "location.soft_deleted"]
    return _audit_qs(scope).filter(action__in=actions, created_at__gte=start, created_at__lte=end).order_by("-created_at", "-id")


def get_assignment_events(scope, *, days=30):
    start, end = date_bounds(scope, days=days)
    actions = ["assignment.created", "assignment.suspended", "assignment.revoked", "assignment.reactivated"]
    return _audit_qs(scope).filter(action__in=actions, created_at__gte=start, created_at__lte=end).order_by("-created_at", "-id")


def get_capacity_events(scope, *, days=30):
    start, end = date_bounds(scope, days=days)
    actions = ["capacity.created", "capacity.updated", "capacity.enabled", "capacity.disabled", "capacity.exceeded"]
    return _audit_qs(scope).filter(action__in=actions, created_at__gte=start, created_at__lte=end).order_by("-created_at", "-id")


def get_settings_events(scope, *, days=30):
    start, end = date_bounds(scope, days=days)
    return _audit_qs(scope).filter(action__in=["settings.created", "settings.updated"], created_at__gte=start, created_at__lte=end).order_by("-created_at", "-id")


def get_warehouse_activity_feed(scope, *, days=30, limit=50):
    start, end = date_bounds(scope, days=days)
    return list(_audit_qs(scope).filter(created_at__gte=start, created_at__lte=end).order_by("-created_at", "-id")[:limit])


def get_warehouse_audit_summary(scope, *, days=30):
    start, end = date_bounds(scope, days=days)
    qs = _audit_qs(scope).filter(created_at__gte=start, created_at__lte=end)
    return {
        "total": qs.count(),
        "lifecycle_total": get_warehouse_lifecycle_events(scope, days=days).count(),
        "location_total": get_location_events(scope, days=days).count(),
        "assignment_total": get_assignment_events(scope, days=days).count(),
        "capacity_total": get_capacity_events(scope, days=days).count(),
        "settings_total": get_settings_events(scope, days=days).count(),
        "top_actions": list(qs.values("action").annotate(count=Count("id")).order_by("-count")[:20]),
        "top_actors": list(qs.filter(actor__isnull=False).values("actor_id", "actor__email").annotate(count=Count("id")).order_by("-count")[:10]),
    }