from django.db import IntegrityError, transaction
from django.utils import timezone

from apps.common.exceptions import ConcurrencyError, DomainError
from apps.warehouse.access.assertions import WarehouseAssertions
from apps.warehouse.constants import AssignmentRole, AssignmentStatus, WarehouseStatus
from apps.warehouse.exceptions import WarehouseArchivedError, WarehouseAssignmentConflictError, WarehouseAssignmentNotFoundError, WarehouseInactiveError, WarehouseNotFoundError
from apps.warehouse.models import UserWarehouseAssignment, Warehouse
from apps.warehouse.services.audit.warehouse_audit import WarehouseAudit


class AssignmentLifecycleService:
    @staticmethod
    @transaction.atomic
    def assign(actor, *, warehouse, user, role=AssignmentRole.OPERATOR, is_primary=False, notes="", request=None):
        WarehouseAssertions.assert_policy(actor, "warehouse.assignment.assign")
        WarehouseAssertions.assert_warehouse_in_tenant(actor, warehouse)
        locked_warehouse = Warehouse.objects.select_for_update().for_tenant(warehouse.tenant).filter(pk=warehouse.pk).first()
        if locked_warehouse is None:
            raise WarehouseNotFoundError(details={"warehouse_id": str(warehouse.pk)})
        if locked_warehouse.status == WarehouseStatus.ARCHIVED:
            raise WarehouseArchivedError(details={"warehouse_id": str(locked_warehouse.pk)})
        if locked_warehouse.status != WarehouseStatus.ACTIVE:
            raise WarehouseInactiveError(details={"warehouse_id": str(locked_warehouse.pk), "status": locked_warehouse.status})

        existing = UserWarehouseAssignment.objects.for_tenant(locked_warehouse.tenant).for_warehouse(locked_warehouse).for_user(user).filter(status=AssignmentStatus.ACTIVE, is_deleted=False).first()
        if existing is not None:
            raise WarehouseAssignmentConflictError(details={"user_id": str(user.pk), "warehouse_id": str(locked_warehouse.pk)})

        if is_primary:
            UserWarehouseAssignment.objects.select_for_update().for_tenant(locked_warehouse.tenant).for_warehouse(locked_warehouse).filter(is_primary=True, is_deleted=False, status=AssignmentStatus.ACTIVE).update(is_primary=False, updated_by=actor.user, updated_at=timezone.now())

        try:
            with transaction.atomic():
                assignment = UserWarehouseAssignment.objects.create(
                    tenant=locked_warehouse.tenant,
                    warehouse=locked_warehouse,
                    user=user,
                    role=role,
                    status=AssignmentStatus.ACTIVE,
                    is_primary=is_primary,
                    notes=notes,
                    assigned_at=timezone.now(),
                    created_by=actor.user,
                    updated_by=actor.user,
                )
        except IntegrityError:
            if UserWarehouseAssignment.all_objects.filter(tenant=locked_warehouse.tenant, warehouse=locked_warehouse, user=user, status=AssignmentStatus.ACTIVE, is_deleted=False).exists():
                raise WarehouseAssignmentConflictError(details={"user_id": str(user.pk), "warehouse_id": str(locked_warehouse.pk)})
            raise ConcurrencyError("Warehouse assignment could not be created due to a concurrent write.")

        WarehouseAudit.record_assignment(assignment=assignment, actor=actor.user, tenant=locked_warehouse.tenant, event_code="warehouse.assignment_created", request=request)
        return assignment

    @staticmethod
    @transaction.atomic
    def update_role(actor, *, assignment, role, request=None):
        WarehouseAssertions.assert_policy(actor, "warehouse.assignment.assign")
        WarehouseAssertions.assert_assignment_in_tenant(actor, assignment)
        locked = UserWarehouseAssignment.objects.select_for_update().for_tenant(assignment.tenant).filter(pk=assignment.pk).first()
        if locked is None:
            raise WarehouseAssignmentNotFoundError(details={"assignment_id": str(assignment.pk)})
        if locked.status != AssignmentStatus.ACTIVE:
            raise DomainError("Only active assignments can change role.", details={"assignment_id": str(locked.pk), "status": locked.status})
        if locked.role == role:
            return locked
        before = {"role": locked.role}
        locked.role = role
        locked.updated_by = actor.user
        locked.save(update_fields=["role", "updated_by", "updated_at"])
        WarehouseAudit.record_assignment(assignment=locked, actor=actor.user, tenant=locked.tenant, event_code="warehouse.assignment_updated", before=before, request=request)
        return locked

    @staticmethod
    @transaction.atomic
    def set_primary(actor, *, assignment, request=None):
        WarehouseAssertions.assert_policy(actor, "warehouse.assignment.set_primary")
        WarehouseAssertions.assert_assignment_in_tenant(actor, assignment)
        locked = UserWarehouseAssignment.objects.select_for_update().for_tenant(assignment.tenant).filter(pk=assignment.pk).first()
        if locked is None:
            raise WarehouseAssignmentNotFoundError(details={"assignment_id": str(assignment.pk)})
        if locked.status != AssignmentStatus.ACTIVE:
            raise DomainError("Only active assignments can be primary.", details={"assignment_id": str(locked.pk), "status": locked.status})
        if locked.is_primary:
            return locked
        UserWarehouseAssignment.objects.select_for_update().for_tenant(locked.tenant).for_warehouse(locked.warehouse).filter(is_primary=True, is_deleted=False).exclude(pk=locked.pk).update(is_primary=False, updated_by=actor.user, updated_at=timezone.now())
        locked.is_primary = True
        locked.updated_by = actor.user
        locked.save(update_fields=["is_primary", "updated_by", "updated_at"])
        WarehouseAudit.record_assignment(assignment=locked, actor=actor.user, tenant=locked.tenant, event_code="warehouse.assignment_set_primary", request=request)
        return locked

    @staticmethod
    @transaction.atomic
    def suspend(actor, *, assignment, reason="", request=None):
        WarehouseAssertions.assert_policy(actor, "warehouse.assignment.revoke")
        WarehouseAssertions.assert_assignment_in_tenant(actor, assignment)
        locked = UserWarehouseAssignment.objects.select_for_update().for_tenant(assignment.tenant).filter(pk=assignment.pk).first()
        if locked is None:
            raise WarehouseAssignmentNotFoundError(details={"assignment_id": str(assignment.pk)})
        if locked.status != AssignmentStatus.ACTIVE:
            raise DomainError("Only active assignments can be suspended.", details={"assignment_id": str(locked.pk), "status": locked.status})
        before = {"status": locked.status, "is_primary": locked.is_primary}
        locked.status = AssignmentStatus.SUSPENDED
        locked.is_primary = False
        locked.updated_by = actor.user
        locked.save(update_fields=["status", "is_primary", "updated_by", "updated_at"])
        WarehouseAudit.record_assignment(assignment=locked, actor=actor.user, tenant=locked.tenant, event_code="warehouse.assignment_suspended", before=before, metadata={"reason": reason} if reason else None, request=request)
        return locked

    @staticmethod
    @transaction.atomic
    def resume(actor, *, assignment, request=None):
        WarehouseAssertions.assert_policy(actor, "warehouse.assignment.assign")
        WarehouseAssertions.assert_assignment_in_tenant(actor, assignment)
        locked = UserWarehouseAssignment.objects.select_for_update().for_tenant(assignment.tenant).filter(pk=assignment.pk).first()
        if locked is None:
            raise WarehouseAssignmentNotFoundError(details={"assignment_id": str(assignment.pk)})
        if locked.status != AssignmentStatus.SUSPENDED:
            raise DomainError("Only suspended assignments can be resumed.", details={"assignment_id": str(locked.pk), "status": locked.status})
        duplicate = UserWarehouseAssignment.objects.for_tenant(locked.tenant).for_warehouse(locked.warehouse).for_user(locked.user).filter(status=AssignmentStatus.ACTIVE, is_deleted=False).exclude(pk=locked.pk).exists()
        if duplicate:
            raise WarehouseAssignmentConflictError(details={"user_id": str(locked.user_id), "warehouse_id": str(locked.warehouse_id)})
        before = {"status": locked.status}
        locked.status = AssignmentStatus.ACTIVE
        locked.updated_by = actor.user
        locked.save(update_fields=["status", "updated_by", "updated_at"])
        WarehouseAudit.record_assignment(assignment=locked, actor=actor.user, tenant=locked.tenant, event_code="warehouse.assignment_resumed", before=before, request=request)
        return locked

    @staticmethod
    @transaction.atomic
    def revoke(actor, *, assignment, reason="", request=None):
        WarehouseAssertions.assert_policy(actor, "warehouse.assignment.revoke")
        WarehouseAssertions.assert_assignment_in_tenant(actor, assignment)
        locked = UserWarehouseAssignment.objects.select_for_update().for_tenant(assignment.tenant).filter(pk=assignment.pk).first()
        if locked is None:
            raise WarehouseAssignmentNotFoundError(details={"assignment_id": str(assignment.pk)})
        if locked.status == AssignmentStatus.REVOKED:
            return locked
        before = {"status": locked.status, "is_primary": locked.is_primary}
        locked.status = AssignmentStatus.REVOKED
        locked.is_primary = False
        locked.revoked_at = timezone.now()
        locked.updated_by = actor.user
        locked.save(update_fields=["status", "is_primary", "revoked_at", "updated_by", "updated_at"])
        WarehouseAudit.record_assignment(assignment=locked, actor=actor.user, tenant=locked.tenant, event_code="warehouse.assignment_revoked", before=before, metadata={"reason": reason} if reason else None, request=request)
        return locked

    @staticmethod
    @transaction.atomic
    def restore(actor, *, assignment, request=None):
        WarehouseAssertions.assert_policy(actor, "warehouse.assignment.assign")
        WarehouseAssertions.assert_assignment_in_tenant(actor, assignment)
        locked = UserWarehouseAssignment.all_objects.select_for_update().filter(tenant=assignment.tenant, pk=assignment.pk, is_deleted=True).first()
        if locked is None:
            raise WarehouseAssignmentNotFoundError(details={"assignment_id": str(assignment.pk)})
        if UserWarehouseAssignment.objects.for_tenant(locked.tenant).for_warehouse(locked.warehouse).for_user(locked.user).filter(status=AssignmentStatus.ACTIVE, is_deleted=False).exclude(pk=locked.pk).exists():
            raise WarehouseAssignmentConflictError(details={"user_id": str(locked.user_id), "warehouse_id": str(locked.warehouse_id)})
        locked.is_deleted = False
        locked.deleted_at = None
        locked.deleted_by = None
        locked.status = AssignmentStatus.ACTIVE
        locked.revoked_at = None
        locked.updated_by = actor.user
        locked.save(update_fields=["is_deleted", "deleted_at", "deleted_by", "status", "revoked_at", "updated_by", "updated_at"])
        WarehouseAudit.record_assignment(assignment=locked, actor=actor.user, tenant=locked.tenant, event_code="warehouse.assignment_restored", request=request)
        return locked

    @staticmethod
    @transaction.atomic
    def soft_delete(actor, *, assignment, reason="", request=None):
        WarehouseAssertions.assert_policy(actor, "warehouse.assignment.revoke")
        WarehouseAssertions.assert_assignment_in_tenant(actor, assignment)
        locked = UserWarehouseAssignment.objects.select_for_update().for_tenant(assignment.tenant).filter(pk=assignment.pk).first()
        if locked is None:
            raise WarehouseAssignmentNotFoundError(details={"assignment_id": str(assignment.pk)})
        before = {"status": locked.status, "is_deleted": locked.is_deleted}
        locked.is_deleted = True
        locked.deleted_at = timezone.now()
        locked.deleted_by = actor.user
        locked.is_primary = False
        locked.status = AssignmentStatus.REVOKED
        locked.revoked_at = timezone.now()
        locked.updated_by = actor.user
        locked.save(update_fields=["is_deleted", "deleted_at", "deleted_by", "is_primary", "status", "revoked_at", "updated_by", "updated_at"])
        WarehouseAudit.record_assignment(assignment=locked, actor=actor.user, tenant=locked.tenant, event_code="warehouse.assignment_deleted", before=before, metadata={"reason": reason} if reason else None, request=request)
        return locked