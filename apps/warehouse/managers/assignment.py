from apps.warehouse.managers.base import WarehouseScopedManager
from apps.warehouse.querysets.assignment import AssignmentQuerySet


class AssignmentManager(WarehouseScopedManager.from_queryset(AssignmentQuerySet)):
    pass