from django.db.models import Q

from apps.procurement.constants import ApprovalStatus, ApprovalTargetType
from apps.procurement.querysets.base import ProcurementQuerySet


class ApprovalQuerySet(ProcurementQuerySet):
    def pending(self):
        return self.filter(status=ApprovalStatus.PENDING)

    def approved(self):
        return self.filter(status=ApprovalStatus.APPROVED)

    def rejected(self):
        return self.filter(status=ApprovalStatus.REJECTED)

    def escalated(self):
        return self.filter(status=ApprovalStatus.ESCALATED)

    def withdrawn(self):
        return self.filter(status=ApprovalStatus.WITHDRAWN)

    def expired(self):
        return self.filter(status=ApprovalStatus.EXPIRED)

    def decided(self):
        return self.filter(status__in=[ApprovalStatus.APPROVED, ApprovalStatus.REJECTED])

    def for_purchase_request(self, request_id):
        if not request_id:
            return self.none()
        return self.filter(target_type=ApprovalTargetType.PURCHASE_REQUEST, target_id=request_id)

    def for_purchase_order(self, order_id):
        if not order_id:
            return self.none()
        return self.filter(target_type=ApprovalTargetType.PURCHASE_ORDER, target_id=order_id)

    def for_target(self, target_type, target_id):
        if not target_type or not target_id:
            return self.none()
        return self.filter(target_type=target_type, target_id=target_id)

    def for_approver(self, user):
        if user is None or not getattr(user, "pk", None):
            return self.none()
        return self.filter(assigned_to=user)

    def for_role(self, role):
        if not role:
            return self.none()
        return self.filter(required_role=role)

    def awaiting_user(self, user):
        qs = self.pending()
        if user is None or not getattr(user, "pk", None):
            return qs.none()
        return qs.filter(Q(assigned_to=user) | Q(assigned_to__isnull=True))

    def ordered_by_step(self):
        return self.order_by("step_order", "created_at")

    def with_target(self):
        return self

    def with_approver(self):
        return self.select_related("assigned_to")

    def stale(self, threshold):
        if threshold is None:
            return self.none()
        return self.pending().filter(updated_at__lt=threshold)

    def overdue(self, threshold):
        if threshold is None:
            return self.none()
        return self.pending().filter(due_at__lt=threshold)

    def for_update(self):
        return self.select_for_update()