from celery import shared_task
from django.utils import timezone

from apps.procurement.constants import ApprovalStatus
from apps.procurement.models import Approval
from apps.procurement.services.audit import ProcurementAudit


@shared_task(bind=True, name="apps.procurement.tasks.approval_reminders.send_approval_reminders")
def send_approval_reminders(self, tenant_id=None):
    now = timezone.now()
    qs = Approval.objects.active().pending().filter(due_at__isnull=False, due_at__lt=now)
    if tenant_id is not None:
        qs = qs.filter(tenant_id=tenant_id)
    sent = 0
    for approval in qs.iterator():
        ProcurementAudit.record_approval(
            approval=approval,
            actor=None,
            tenant=approval.tenant,
            event_code="procurement.approval_reminder_sent",
            metadata={"target_type": approval.target_type, "target_id": approval.target_id},
        )
        sent += 1
    return {"reminders_sent": sent, "generated_at": now.isoformat()}