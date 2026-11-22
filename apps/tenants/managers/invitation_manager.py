from django.db import models

from apps.tenants.querysets import InvitationQuerySet


class InvitationManager(models.Manager.from_queryset(InvitationQuerySet)):
    use_in_migrations = True

    def resolve_by_token_hash(self, token_hash, *, tenant=None):
        if not token_hash:
            return None
        queryset = self.for_token_hash(token_hash)
        if tenant is not None:
            queryset = queryset.for_tenant(tenant)
        return queryset.first()

    def has_pending_for_email(self, email, tenant):
        return self.pending_for_email_in_tenant(email, tenant).exists()

    def latest_pending_for_email(self, email, tenant):
        return self.pending_for_email_in_tenant(email, tenant).order_by("-created_at").first()