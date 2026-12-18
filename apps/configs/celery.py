from __future__ import annotations

from typing import Any

from celery import Celery

from apps.configs.services.storage import supported_backend_types


app = Celery("stockflow_configs")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()


BEAT_SCHEDULE: dict[str, dict[str, Any]] = {
    "configs-health-run-due-probes": {"task": "configs.health.run_due_probes", "schedule": 60.0, "options": {"queue": "configs_health"}},
    "configs-health-deep-check": {"task": "configs.health.deep_check", "schedule": 300.0, "options": {"queue": "configs_health"}},
    "configs-health-system-snapshot": {"task": "configs.health.system_snapshot", "schedule": 600.0, "options": {"queue": "configs_health"}},
    "configs-maintenance-tick-windows": {"task": "configs.maintenance.tick_windows", "schedule": 30.0, "options": {"queue": "configs_maintenance"}},
    "configs-maintenance-sweep-expired-locks": {"task": "configs.maintenance.sweep_expired_locks", "schedule": 300.0, "options": {"queue": "configs_maintenance"}},
    "configs-encryption-rotate-due": {"task": "configs.encryption.rotate_due", "schedule": 3600.0, "options": {"queue": "configs_encryption"}},
    "configs-encryption-check-expiry": {"task": "configs.encryption.check_expiry", "schedule": 86400.0, "options": {"queue": "configs_encryption"}},
    "configs-risk-ingest-signals": {"task": "configs.risk.ingest_signals", "schedule": 1800.0, "options": {"queue": "configs_risk"}},
    "configs-risk-periodic-assessment": {"task": "configs.risk.periodic_assessment", "schedule": 86400.0, "options": {"queue": "configs_risk"}},
    "configs-backup-verify-pending": {"task": "configs.backup.verify_pending", "schedule": 3600.0, "options": {"queue": "configs_backup"}},
    "configs-cleanup-jobs": {"task": "configs.cleanup.jobs", "schedule": 86400.0, "options": {"queue": "configs_cleanup"}},
    "configs-cleanup-health-history": {"task": "configs.cleanup.health_history", "schedule": 86400.0, "options": {"queue": "configs_cleanup"}},
    "configs-cleanup-snapshots": {"task": "configs.cleanup.snapshots", "schedule": 86400.0, "options": {"queue": "configs_cleanup"}},
    "configs-cleanup-risk-signals": {"task": "configs.cleanup.risk_signals", "schedule": 86400.0, "options": {"queue": "configs_cleanup"}},
    "configs-cleanup-retention-runs": {"task": "configs.cleanup.retention_runs", "schedule": 86400.0, "options": {"queue": "configs_cleanup"}},
}


TASK_ROUTES: dict[str, dict[str, Any]] = {
    "configs.health.*": {"queue": "configs_health"},
    "configs.maintenance.*": {"queue": "configs_maintenance"},
    "configs.encryption.*": {"queue": "configs_encryption"},
    "configs.risk.*": {"queue": "configs_risk"},
    "configs.backup.*": {"queue": "configs_backup"},
    "configs.recovery.*": {"queue": "configs_recovery"},
    "configs.cleanup.*": {"queue": "configs_cleanup"},
    "configs.database.*": {"queue": "configs_database"},
}


def register_with_project(app_instance: Any) -> Any:
    existing_beat = getattr(app_instance.conf, "beat_schedule", None) or {}
    app_instance.conf.beat_schedule = {**existing_beat, **BEAT_SCHEDULE}
    existing_routes = getattr(app_instance.conf, "task_routes", None) or {}
    app_instance.conf.task_routes = {**existing_routes, **TASK_ROUTES}
    return app_instance


def available_queues() -> list[str]:
    return sorted({route["queue"] for route in TASK_ROUTES.values()})


def supported_backends() -> list[str]:
    return supported_backend_types()