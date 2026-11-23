from django.db.models import Q

from apps.accounts.querysets.base import SoftDeleteQuerySet


class PermissionQuerySet(SoftDeleteQuerySet):
    def for_tenant(self, tenant):
        if tenant is None:
            return self.none()
        return self.filter(Q(tenant=tenant) | Q(tenant__isnull=True, is_system=True))

    def system(self):
        return self.filter(tenant__isnull=True, is_system=True)

    def custom_for_tenant(self, tenant):
        if tenant is None:
            return self.none()
        return self.filter(tenant=tenant, is_system=False)

    def by_code(self, code):
        if not code:
            return self.none()
        return self.filter(code=code)

    def by_codes(self, codes):
        cleaned = [c for c in (codes or []) if c]
        if not cleaned:
            return self.none()
        return self.filter(code__in=cleaned)

    def by_resource(self, resource):
        if not resource:
            return self.none()
        return self.filter(resource=resource)

    def by_action(self, action):
        if not action:
            return self.none()
        return self.filter(action=action)

    def by_resource_action(self, resource, action):
        if not resource or not action:
            return self.none()
        return self.filter(resource=resource, action=action)

    def with_roles(self):
        return self.prefetch_related("roles")