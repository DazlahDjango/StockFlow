from __future__ import annotations

from typing import Any

from celery import shared_task
from celery.utils.log import get_task_logger

from apps.configs.access.actor import ConfigsActor
from apps.configs.constants import BackupScope, BackupType
from apps.configs.services.backup_service import run_full_backup, run_incremental_backup, prune_backups
from apps.configs.services.backup import verify_all_unverified, verify_backup_restore
from apps.configs.managers.backup import BackupJobManager
from apps.configs.utils import sanitize_error_message


logger = get_task_logger(__name__)


@shared_task(name="configs.backup.create_full", bind=True, max_retries=2, default_retry_delay=60)
def backup_create_full_task(self: Any, *, scope: str = BackupScope.DATABASE.value, target_tenant_id: str = "", storage_backend_ids: list[int] | None = None) -> dict[str, Any]:
    try:
        return run_full_backup(actor=ConfigsActor.system(), scope=scope, target_tenant_id=target_tenant_id, storage_backend_ids=storage_backend_ids, verify=True)
    except Exception as exc:
        logger.exception("backup_create_full failed")
        raise self.retry(exc=exc)


@shared_task(name="configs.backup.create_incremental", bind=True, max_retries=2, default_retry_delay=60)
def backup_create_incremental_task(self: Any, *, scope: str = BackupScope.DATABASE.value, target_tenant_id: str = "", parent_backup_id: int | None = None, storage_backend_ids: list[int] | None = None) -> dict[str, Any]:
    try:
        return run_incremental_backup(actor=ConfigsActor.system(), scope=scope, target_tenant_id=target_tenant_id, parent_backup_id=parent_backup_id, storage_backend_ids=storage_backend_ids, verify=True)
    except Exception as exc:
        logger.exception("backup_create_incremental failed")
        raise self.retry(exc=exc)


@shared_task(name="configs.backup.verify")
def backup_verify_task(*, backup_id: int) -> dict[str, Any]:
    backup = BackupJobManager().filter(id=backup_id).first()
    if backup is None:
        return {"backup_id": backup_id, "error": "not_found"}
    return verify_backup_restore(backup=backup, actor=ConfigsActor.system())


@shared_task(name="configs.backup.verify_pending")
def backup_verify_pending_task(*, limit: int = 10) -> list[dict[str, Any]]:
    return verify_all_unverified(actor=ConfigsActor.system(), limit=limit)


@shared_task(name="configs.backup.prune")
def backup_prune_task(*, older_than_days: int | None = None, dry_run: bool = False) -> dict[str, Any]:
    return prune_backups(actor=ConfigsActor.system(), dry_run=dry_run, older_than_days=older_than_days)