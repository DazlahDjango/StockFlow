from django.db import models
from django.db.models import Count, Q
from django.utils import timezone

from apps.tenants.constants import TenantStatus


class TenantQuerySet(models.QuerySet):
    def active(self):
        return self.filter(status=TenantStatus.ACTIVE)

    def suspended(self):
        return self.filter(status=TenantStatus.SUSPENDED)

    def archived(self):
        return self.filter(status=TenantStatus.ARCHIVED)

    def not_archived(self):
        return self.exclude(status=TenantStatus.ARCHIVED)

    def by_slug(self, slug):
        if not slug:
            return self.none()
        return self.filter(slug__iexact=slug.strip())

    def by_slug_exact(self, slug):
        if not slug:
            return self.none()
        return self.filter(slug=slug)

    def for_user(self, user):
        if user is None or not getattr(user, "is_authenticated", False):
            return self.none()
        return self.filter(memberships__user=user, memberships__is_active=True, memberships__status="active").distinct()

    def owned_by(self, user):
        if user is None:
            return self.none()
        return self.filter(owner=user)

    def with_member_counts(self):
        return self.annotate(member_count=Count("memberships", filter=Q(memberships__is_active=True, memberships__status="active")))

    def with_active_membership_for(self, user):
        if user is None:
            return self.none()
        return self.annotate(is_member=models.Exists(self.model._meta.get_field("memberships").related_model.objects.filter(tenant=models.OuterRef("pk"), user=user, is_active=True, status="active")))

    def search(self, term):
        if not term:
            return self
        return self.filter(Q(name__icontains=term) | Q(slug__icontains=term) | Q(legal_name__icontains=term))

    def expired_archive_candidates(self, before):
        if before is None:
            return self.none()
        return self.filter(status=TenantStatus.ARCHIVED, archived_at__lt=before)

    def all_tenants(self):
        return self