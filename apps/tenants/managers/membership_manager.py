from django.db import models

from apps.tenants.querysets import MembershipQuerySet


class MembershipManager(models.Manager.from_queryset(MembershipQuerySet)):
    use_in_migrations = True

    def resolve_for(self, user, tenant):
        if user is None or tenant is None:
            return None
        return self.active_for_user_in_tenant(user, tenant).first()

    def exists_for(self, user, tenant):
        if user is None or tenant is None:
            return False
        return self.for_user_in_tenant(user, tenant).exists()

    def is_active_for(self, user, tenant):
        return self.resolve_for(user, tenant) is not None

    def active_role_for(self, user, tenant):
        membership = self.resolve_for(user, tenant)
        return membership.role if membership is not None else None

    def create_membership(self, *, tenant, user, role, status, is_active, invited_by=None, **extra):
        payload = {
            "tenant": tenant,
            "user": user,
            "role": role,
            "status": status,
            "is_active": is_active,
            "invited_by": invited_by,
        }
        payload.update(extra)
        return self.create(**payload)