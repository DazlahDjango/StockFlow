from __future__ import annotations

from typing import Any

from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver

from apps.configs.models import BackupJob, EncryptionKey, HealthCheckResult, PlatformAuditEvent, PlatformJob, RestoreJob


@receiver(pre_save, sender=PlatformAuditEvent)
def prevent_audit_event_update(sender: Any, instance: PlatformAuditEvent, **kwargs: Any) -> None:
    if instance.pk is not None:
        raise PermissionError("PlatformAuditEvent is append-only and cannot be updated.")


@receiver(post_save, sender=BackupJob)
def on_backup_job_saved(sender: Any, instance: BackupJob, created: bool, **kwargs: Any) -> None:
    if created:
        return


@receiver(post_save, sender=RestoreJob)
def on_restore_job_saved(sender: Any, instance: RestoreJob, created: bool, **kwargs: Any) -> None:
    if created:
        return


@receiver(post_save, sender=EncryptionKey)
def on_encryption_key_saved(sender: Any, instance: EncryptionKey, created: bool, **kwargs: Any) -> None:
    if created:
        return


@receiver(post_save, sender=HealthCheckResult)
def on_health_result_saved(sender: Any, instance: HealthCheckResult, created: bool, **kwargs: Any) -> None:
    if created and instance.state_changed:
        return


@receiver(post_save, sender=PlatformJob)
def on_platform_job_saved(sender: Any, instance: PlatformJob, created: bool, **kwargs: Any) -> None:
    if created:
        return