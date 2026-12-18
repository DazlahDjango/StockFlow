from __future__ import annotations

from typing import Any

from celery import shared_task
from celery.utils.log import get_task_logger

from apps.configs.managers.maintenance import MaintenanceWindowManager, PlatformLockManager
from apps.configs.utils import now


logger = get_task_logger(__name__)


@shared_task(name="configs.maintenance.tick_windows")
def maintenance_tick_windows_task() -> dict[str, Any]:
    window_manager = MaintenanceWindowManager()
    started = 0
    completed = 0
    for window in window_manager.due_to_start():
        window_manager.start(window.id)
        started += 1
    for window in window_manager.due_to_end():
        window_manager.complete(window.id)
        completed += 1
    return {"started": started, "completed": completed, "at": now().isoformat()}


@shared_task(name="configs.maintenance.sweep_expired_locks")
def maintenance_sweep_expired_locks_task() -> dict[str, Any]:
    released = PlatformLockManager().force_release_expired()
    return {"released": released, "at": now().isoformat()}