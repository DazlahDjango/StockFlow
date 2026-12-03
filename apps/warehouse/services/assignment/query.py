from apps.warehouse.access.assertions import WarehouseAssertions
from apps.warehouse.constants import AssignmentStatus
from apps.warehouse.exceptions import WarehouseAssignmentNotFoundError, WarehouseNotFoundError
from apps.warehouse.models import UserWarehouseAssignment, Warehouse


class AssignmentQueryService:
    @staticmethod
    def get(actor, *, assignment_id, tenant, include_deleted=False):
        WarehouseAssertions.assert_policy(actor, "warehouse.assignment.view")
        WarehouseAssertions.assert_tenant(actor, tenant.pk)
        qs = UserWarehouseAssignment.all_objects if include_deleted else UserWarehouseAssignment.objects
        assignment = qs.for_tenant(tenant).filter(pk=assignment_id).first()
        if assignment is None:
            raise WarehouseAssignmentNotFoundError(details={"assignment_id": str(assignment_id)})
        return assignment

    @staticmethod
    def list_for_warehouse(actor, *, warehouse, status=None, role=None, include_deleted=False):
        WarehouseAssertions.assert_policy(actor, "warehouse.assignment.view")
        WarehouseAssertions.assert_warehouse_in_tenant(actor, warehouse)
        qs = UserWarehouseAssignment.all_objects if include_deleted else UserWarehouseAssignment.objects
        qs = qs.for_tenant(warehouse.tenant).for_warehouse(warehouse)
        if status is not None:
            qs = qs.for_status(status)
        if role is not None:
            qs = qs.for_role(role)
        return qs.detailed().newest_first()

    @staticmethod
    def list_for_user(actor, *, tenant, user, include_deleted=False):
        WarehouseAssertions.assert_policy(actor, "warehouse.assignment.view")
        WarehouseAssertions.assert_tenant(actor, tenant.pk)
        qs = UserWarehouseAssignment.all_objects if include_deleted else UserWarehouseAssignment.objects
        qs = qs.for_tenant(tenant).for_user(user)
        return qs.detailed().newest_first()

    @staticmethod
    def active_assignments_count(actor, *, warehouse):
        WarehouseAssertions.assert_policy(actor, "warehouse.assignment.view")
        WarehouseAssertions.assert_warehouse_in_tenant(actor, warehouse)
        return UserWarehouseAssignment.objects.for_tenant(warehouse.tenant).for_warehouse(warehouse).filter(status=AssignmentStatus.ACTIVE, is_deleted=False).count()