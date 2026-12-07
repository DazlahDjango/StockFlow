from apps.procurement.managers.base import ProcurementManager
from apps.procurement.querysets.sequence import SequenceQuerySet


class SequenceManager(ProcurementManager.from_queryset(SequenceQuerySet)):
    def active(self):
        return self.get_queryset().active()

    def for_scope(self, scope):
        return self.get_queryset().for_scope(scope)

    def current(self):
        return self.get_queryset().current()