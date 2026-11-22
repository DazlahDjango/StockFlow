from django.contrib.auth import get_user_model
from django.db import models


class UserQuerySet(models.QuerySet):
    def active(self):
        return self.filter(is_active=True)

    def inactive(self):
        return self.filter(is_active=False)

    def verified(self):
        return self.filter(is_verified=True)

    def unverified(self):
        return self.filter(is_verified=False)

    def staff(self):
        return self.filter(is_staff=True)

    def superusers(self):
        return self.filter(is_superuser=True)

    def with_email(self, email):
        if not email:
            return self.none()
        return self.filter(email__iexact=email.strip())

    def for_tenant(self, tenant):
        if tenant is None:
            return self.none()
        return self.filter(memberships__tenant=tenant, memberships__is_active=True).distinct()

    def with_role_in_tenant(self, tenant, role):
        if tenant is None or role is None:
            return self.none()
        return self.filter(memberships__tenant=tenant, memberships__role=role, memberships__is_active=True).distinct()

    def with_active_membership_in(self, tenant):
        if tenant is None:
            return self.none()
        return self.filter(memberships__tenant=tenant, memberships__is_active=True).distinct()