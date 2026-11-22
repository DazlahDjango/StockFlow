from datetime import timedelta

from celery import shared_task
from django.db import transaction
from django.utils import timezone

from apps.common.constants import AuditAction
from apps.common.services.audit import record_audit
from apps.tenants.constants import INVITATION_TTL_HOURS, InvitationStatus, QuotaKey
from apps.tenants.models import TenantInvitation
from apps.tenants.services.quota import decrement_quota


@shared_task(bind=True, max_retries=3, default_retry_delay=300)
def expire_pending_invitations(self):
    now = timezone.now()
    cutoff = now - timedelta(hours=INVITATION_TTL_HOURS)
    expired_ids = list(
        TenantInvitation.objects.pending().filter(expires_at__lte=now).values_list("id", flat=True)[:500]
    )
    marked = 0
    for invitation_id in expired_ids:
        try:
            with transaction.atomic():
                invitation = TenantInvitation.objects.select_for_update().filter(pk=invitation_id, status=InvitationStatus.PENDING).first()
                if invitation is None:
                    continue
                invitation.mark_expired()
                decrement_quota(tenant=invitation.tenant, key=QuotaKey.USERS)
                record_audit(
                    action=AuditAction.UPDATE,
                    target=invitation,
                    after={"status": invitation.status},
                    actor=None,
                    tenant=invitation.tenant,
                    tenant_required=True,
                )
                marked += 1
        except Exception as exc:
            raise self.retry(exc=exc)
    return {"checked": len(expired_ids), "marked": marked}