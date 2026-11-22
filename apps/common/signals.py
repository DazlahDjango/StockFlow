from django.db.models.signals import post_save
from django.dispatch import receiver

from apps.common.constants import AuditAction
from apps.common.models import AuditEvent


_AUDITED_MODELS: set = set()


def register_audited_model(sender, *, action=AuditAction.UPDATE):
    _AUDITED_MODELS.add(sender)


@receiver(post_save, sender=AuditEvent, dispatch_uid="common.audit_event.immutable_guard")
def _prevent_audit_mutation(sender, instance, created, **kwargs):
    if not created:
        raise RuntimeError("AuditEvent records are append-only and must not be updated.")