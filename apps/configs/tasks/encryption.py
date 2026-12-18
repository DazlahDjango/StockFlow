from __future__ import annotations

from typing import Any

from celery import shared_task
from celery.utils.log import get_task_logger

from apps.configs.access.actor import ConfigsActor
from apps.configs.constants import RiskSeverity, RiskSignalType
from apps.configs.managers.encryption import EncryptionKeyManager
from apps.configs.services.audit import emit_system_event
from apps.configs.services.encryption_service import rotate_due_keys
from apps.configs.services.risk_service import raise_signal


logger = get_task_logger(__name__)


@shared_task(name="configs.encryption.rotate_due", bind=True, max_retries=2, default_retry_delay=120)
def encryption_rotate_due_task(self: Any) -> dict[str, Any]:
    try:
        results = rotate_due_keys(actor=ConfigsActor.system())
        return {"processed": len(results), "results": results}
    except Exception as exc:
        logger.exception("encryption_rotate_due failed")
        raise self.retry(exc=exc)


@shared_task(name="configs.encryption.check_expiry")
def encryption_check_expiry_task() -> dict[str, Any]:
    manager = EncryptionKeyManager()
    expiring = list(manager.expiring_within_days(30))
    expired = list(manager.expired())
    if expired:
        raise_signal(signal_type=RiskSignalType.KEY_EXPIRING.value, severity=RiskSeverity.CRITICAL.value, actor=None, details={"expired_count": len(expired), "key_ids": [key.id for key in expired]})
    elif expiring:
        raise_signal(signal_type=RiskSignalType.KEY_EXPIRING.value, severity=RiskSeverity.HIGH.value, actor=None, details={"expiring_count": len(expiring), "key_ids": [key.id for key in expiring]})
    emit_system_event(action="key_used", target_type="system", target_id="", parameters={"expiring": len(expiring), "expired": len(expired)})
    return {"expiring": len(expiring), "expired": len(expired)}