from django.db import models
from django.db.models import Q

from apps.tenants.constants import MembershipStatus


class MembershipQuerySet(models.QuerySet):
    def active(self):
        return self.filter(status=MembershipStatus.ACTIVE, is_active=True, is_deleted=False)

    def invited(self):
        return self.filter(status=MembershipStatus.INVITED)

    def suspended(self):
        return self.filter(status=MembershipStatus.SUSPENDED)

    def removed(self):
        return self.filter(status=MembershipStatus.REMOVED)

    def for_tenant(self, tenant):
        if tenant is None:
            return self.none()
        return self.filter(tenant=tenant)

    def for_tenant_id(self, tenant_id):
        if tenant_id is None:
            return self.none()
        return self.filter(tenant_id=tenant_id)

    def for_user(self, user):
        if user is None:
            return self.none()
        return self.filter(user=user)

    def for_user_in_tenant(self, user, tenant):
        if user is None or tenant is None:
            return self.none()
        return self.filter(user=user, tenant=tenant)

    def active_for_user_in_tenant(self, user, tenant):
        return self.for_user_in_tenant(user, tenant).active()

    def for_role(self, role):
        if not role:
            return self.none()
        return self.filter(role=role)

    def owners(self):
        return self.filter(role="business_owner", status=MembershipStatus.ACTIVE, is_active=True)

    def owners_in_tenant(self, tenant):
        return self.for_tenant(tenant).owners()

    def admins(self):
        return self.filter(role__in=("system_admin", "business_owner"), status=MembershipStatus.ACTIVE, is_active=True)

    def admins_in_tenant(self, tenant):
        return self.for_tenant(tenant).admins()

    def with_user(self):
        return self.select_related("user")

    def with_tenant(self):
        return self.select_related("tenant")

    def search_users(self, term):
        if not term:
            return self
        return self.filter(Q(user__email__icontains=term) | Q(user__first_name__icontains=term) | Q(user__last_name__icontains=term))

    def not_removed(self):
        return self.exclude(status=MembershipStatus.REMOVED)

    def all_memberships(self):
        return self