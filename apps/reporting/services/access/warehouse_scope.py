# apps/reporting/services/access/warehouse_scope.py
from django.db.models import Q

__all__ = ["resolve_actor_warehouse_ids", "actor_is_warehouse_unrestricted"]


def actor_is_warehouse_unrestricted(actor):
    if actor is None:
        return False
    return bool(
        getattr(actor, "is_tenant_owner", False)
        or getattr(actor, "is_tenant_admin", False)
        or getattr(actor, "is_platform_admin", False)
        or getattr(actor, "is_superuser", False)
    )


def resolve_actor_warehouse_ids(actor, tenant_id):
    if actor is None:
        return None
    explicit = getattr(actor, "warehouse_ids", None)
    if explicit is not None:
        return frozenset(int(w) for w in explicit)
    if actor_is_warehouse_unrestricted(actor):
        return None
    if tenant_id is None:
        return frozenset()
    user_id = getattr(actor, "user_id", None)
    if not user_id:
        return frozenset()
    from apps.warehouse.models import UserWarehouseAssignment
    from apps.warehouse.constants import AssignmentStatus
    try:
        ids = (
            UserWarehouseAssignment.objects
            .filter(tenant_id=tenant_id, user_id=user_id, status=AssignmentStatus.ACTIVE, is_deleted=False)
            .values_list("warehouse_id", flat=True)
        )
        return frozenset(int(w) for w in ids)
    except Exception:
        return frozenset()