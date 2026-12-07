from django.db.models import Q

from apps.procurement.querysets.base import ProcurementQuerySet


class SequenceQuerySet(ProcurementQuerySet):
    def for_scope(self, scope):
        if not scope:
            return self.none()
        return self.filter(scope=scope)

    def by_prefix(self, prefix):
        if not prefix:
            return self.none()
        return self.filter(prefix=prefix)

    def active(self):
        return self.filter(is_active=True, is_deleted=False)

    def for_update(self):
        return self.select_for_update()

    def search(self, term):
        if not term:
            return self
        term = str(term).strip()
        if not term:
            return self
        return self.filter(Q(prefix__icontains=term) | Q(name__icontains=term))

    def current(self):
        return self.filter(is_active=True, is_deleted=False).order_by("scope", "name")