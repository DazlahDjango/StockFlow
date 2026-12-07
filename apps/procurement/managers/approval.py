from apps.procurement.managers.base import ProcurementManager
from apps.procurement.querysets.approval import ApprovalQuerySet


class ApprovalManager(ProcurementManager.from_queryset(ApprovalQuerySet)):
    def pending(self):
        return self.get_queryset().pending()

    def awaiting_user(self, user):
        return self.get_queryset().awaiting_user(user)

    def for_target(self, target_type, target_id):
        return self.get_queryset().for_target(target_type, target_id)

    def overdue(self, threshold):
        return self.get_queryset().overdue(threshold)

    def stale(self, threshold):
        return self.get_queryset().stale(threshold)