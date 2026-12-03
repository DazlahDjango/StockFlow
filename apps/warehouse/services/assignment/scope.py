from apps.warehouse.constants import AssignmentStatus
from apps.warehouse.models import UserWarehouseAssignment


class AssignmentScopeService:
    @staticmethod
    def warehouse_ids_for_user(tenant, user):
        if tenant is None or user is None:
            return frozenset()
        ids = UserWarehouseAssignment.objects.for_tenant(tenant).for_user(user).filter(status=AssignmentStatus.ACTIVE, is_deleted=False).values_list("warehouse_id", flat=True)
        return frozenset(ids)

    @staticmethod
    def primary_warehouse_for_user(tenant, user):
        if tenant is None or user is None:
            return None
        return UserWarehouseAssignment.objects.for_tenant(tenant).for_user(user).filter(status=AssignmentStatus.ACTIVE, is_primary=True, is_deleted=False).first()

    @staticmethod
    def has_assignment(tenant, user, warehouse):
        if tenant is None or user is None or warehouse is None:
            return False
        return UserWarehouseAssignment.objects.for_tenant(tenant).for_user(user).for_warehouse(warehouse).filter(status=AssignmentStatus.ACTIVE, is_deleted=False).exists()

    @staticmethod
    def role_for_user(tenant, user, warehouse):
        if tenant is None or user is None or warehouse is None:
            return None
        row = UserWarehouseAssignment.objects.for_tenant(tenant).for_user(user).for_warehouse(warehouse).filter(status=AssignmentStatus.ACTIVE, is_deleted=False).only("role").first()
        return row.role if row is not None else None