from __future__ import annotations

from typing import Any

from django.utils import timezone

from apps.configs.access.actor import ConfigsActor
from apps.configs.access.policies import assert_can_perform_action
from apps.configs.constants import AuditAction, ConfigDefaults, RecoveryMode, RecoveryStatus, RestoreTarget
from apps.configs.exceptions import RecoveryActiveJobError, RecoveryExecutionError, RecoveryPlanNotFoundError, RecoveryPreflightError
from apps.configs.managers.backup import BackupJobManager
from apps.configs.managers.recovery import RecoveryPlanManager, RestoreJobManager, RestoreVerificationManager
from apps.configs.services.audit import emit_success
from apps.configs.services.recovery.full import build_restore_job, execute_restore, record_verification, rollback_restore, run_preflight, verify_restore
from apps.configs.services.recovery.pitr import build_pitr_restore_job, execute_pitr, run_preflight as run_pitr_preflight
from apps.configs.services.recovery.promote import build_verification_report, evaluate_promotion_gates, promote_restore, verify_after_restore, verify_promotion_safety
from apps.configs.services.recovery.tenant_restore import build_tenant_restore_job, execute_tenant_restore, run_preflight as run_tenant_preflight
from apps.configs.utils import generate_correlation_id, now


def create_plan(*, name: str, mode: str, actor: ConfigsActor, target_tenant_id: str = "", target: str = RestoreTarget.STAGING.value, rto_minutes: int | None = None, rpo_minutes: int | None = None, is_default: bool = False, runbook_steps: list[Any] | None = None) -> dict[str, Any]:
    assert_can_perform_action(actor, AuditAction.RECOVERY_PLAN_CREATED.value)
    plan = RecoveryPlanManager().create(name=name, mode=mode, target_tenant_id=target_tenant_id, target=target, rto_minutes=rto_minutes, rpo_minutes=rpo_minutes, is_default=is_default, runbook_steps=runbook_steps or [])
    emit_success(actor=actor, action=AuditAction.RECOVERY_PLAN_CREATED.value, target_type="recovery_plan", target_id=str(plan.id), parameters={"name": name, "mode": mode})
    return _serialize_plan(plan)


def update_plan(*, plan_id: int, actor: ConfigsActor, **fields: Any) -> dict[str, Any]:
    assert_can_perform_action(actor, AuditAction.RECOVERY_PLAN_UPDATED.value)
    manager = RecoveryPlanManager()
    plan = manager.filter(id=plan_id).first()
    if plan is None:
        raise RecoveryPlanNotFoundError(f"Recovery plan {plan_id} not found.")
    allowed = {"name", "target_tenant_id", "target", "rto_minutes", "rpo_minutes", "is_enabled", "is_default", "is_primary", "priority", "runbook_steps"}
    payload = {key: value for key, value in fields.items() if key in allowed}
    if payload:
        manager.filter(id=plan_id).update(**payload)
    emit_success(actor=actor, action=AuditAction.RECOVERY_PLAN_UPDATED.value, target_type="recovery_plan", target_id=str(plan_id), parameters={"fields": list(payload.keys())})
    return _serialize_plan(manager.filter(id=plan_id).first())


def list_plans(*, mode: str | None = None) -> list[dict[str, Any]]:
    manager = RecoveryPlanManager()
    queryset = manager.alive().ordered_by_priority()
    if mode:
        queryset = queryset.by_mode(mode)
    return [_serialize_plan(plan) for plan in queryset]


def run_full_recovery(*, actor: ConfigsActor, source_backup_id: int | None = None, plan_id: int | None = None, target: str = RestoreTarget.STAGING.value, target_database: str = "", execute: bool = True) -> dict[str, Any]:
    assert_can_perform_action(actor, AuditAction.RECOVERY_STARTED.value)
    plan = _resolve_plan(plan_id=plan_id, mode=RecoveryMode.FULL_SYSTEM.value)
    backup = BackupJobManager().filter(id=source_backup_id).first() if source_backup_id else BackupJobManager().latest_good_for_restore(backup_type="full")
    if backup is None:
        raise RecoveryPreflightError("No usable backup for full recovery.")
    job = build_restore_job(plan=plan, source_backup=backup, target=target, target_database=target_database, actor=actor)
    context = run_preflight(restore_job=job, backup=backup, plan=plan, actor=actor)
    if not execute:
        return {"restore_job_id": job.id, "preflight": context.preflight_checks}
    result = execute_restore(restore_job=job, backup=backup, actor=actor, context=context)
    return {"restore_job_id": job.id, "result": result}


def run_pitr_recovery(*, actor: ConfigsActor, target_time: Any, plan_id: int | None = None, target: str = RestoreTarget.STAGING.value, target_database: str = "", execute: bool = True) -> dict[str, Any]:
    assert_can_perform_action(actor, AuditAction.RECOVERY_STARTED.value)
    plan = _resolve_plan(plan_id=plan_id, mode=RecoveryMode.PITR.value)
    job = build_pitr_restore_job(plan=plan, target_time=target_time, target=target, target_database=target_database, actor=actor)
    context = run_pitr_preflight(restore_job=job, target_time=target_time, plan=plan, actor=actor)
    if not execute:
        return {"restore_job_id": job.id, "preflight": context.preflight_checks}
    result = execute_pitr(restore_job=job, target_time=target_time, actor=actor, context=context)
    return {"restore_job_id": job.id, "result": result}


def run_tenant_recovery(*, actor: ConfigsActor, tenant_id: str, source_backup_id: int, plan_id: int | None = None, target_database: str = "", execute: bool = True) -> dict[str, Any]:
    assert_can_perform_action(actor, AuditAction.TENANT_RESTORE_STARTED.value)
    plan = _resolve_plan(plan_id=plan_id, mode=RecoveryMode.TENANT.value)
    backup = BackupJobManager().filter(id=source_backup_id).first()
    if backup is None:
        raise RecoveryPreflightError(f"Backup {source_backup_id} not found.")
    job = build_tenant_restore_job(plan=plan, source_backup=backup, tenant_id=tenant_id, target_database=target_database, actor=actor)
    context = run_tenant_preflight(restore_job=job, source_backup=backup, tenant_id=tenant_id, plan=plan, actor=actor)
    if not execute:
        return {"restore_job_id": job.id, "preflight": context.preflight_checks}
    result = execute_tenant_restore(restore_job=job, source_backup=backup, tenant_id=tenant_id, actor=actor, context=context)
    return {"restore_job_id": job.id, "result": result}


def promote_staged_restore(*, restore_job_id: int, actor: ConfigsActor) -> dict[str, Any]:
    job = RestoreJobManager().filter(id=restore_job_id).first()
    if job is None:
        raise RecoveryExecutionError(f"Restore job {restore_job_id} not found.")
    return promote_restore(restore_job=job, actor=actor)


def list_restore_jobs(*, status: str | None = None, mode: str | None = None, limit: int = 50, offset: int = 0) -> dict[str, Any]:
    manager = RestoreJobManager()
    queryset = manager.get_queryset()
    if status:
        queryset = queryset.filter(status=status)
    if mode:
        queryset = queryset.by_mode(mode)
    total = queryset.count()
    jobs = list(queryset.ordered_newest()[max(0, offset):max(0, offset) + max(1, min(limit, 500))])
    return {"total": total, "count": len(jobs), "jobs": [_serialize_restore_job(job) for job in jobs]}


def get_restore_job(*, restore_job_id: int) -> dict[str, Any]:
    job = RestoreJobManager().filter(id=restore_job_id).first()
    if job is None:
        raise RecoveryExecutionError(f"Restore job {restore_job_id} not found.")
    return _serialize_restore_job(job)


def restore_verifications(*, restore_job_id: int) -> dict[str, Any]:
    return RestoreVerificationManager().summary_for_job(restore_job_id)


def schedule_dr_drill(*, actor: ConfigsActor, plan_id: int | None = None) -> dict[str, Any]:
    assert_can_perform_action(actor, AuditAction.DR_DRILL_STARTED.value)
    plan = _resolve_plan(plan_id=plan_id, mode=RecoveryMode.FULL_SYSTEM.value)
    backup = BackupJobManager().latest_good_for_restore(backup_type="full")
    if backup is None:
        raise RecoveryPreflightError("No usable full backup for DR drill.")
    job = build_restore_job(plan=plan, source_backup=backup, target=RestoreTarget.SCRATCH.value, actor=actor)
    context = run_preflight(restore_job=job, backup=backup, plan=plan, actor=actor)
    result = execute_restore(restore_job=job, backup=backup, actor=actor, context=context)
    RecoveryPlanManager().record_drill(plan.id, drilled_at=now())
    emit_success(actor=actor, action=AuditAction.DR_DRILL_SUCCEEDED.value, target_type="recovery_plan", target_id=str(plan.id), parameters={"restore_job_id": job.id})
    return {"drill_id": job.id, "plan_id": plan.id, "result": result}


def _resolve_plan(*, plan_id: int | None, mode: str) -> Any:
    manager = RecoveryPlanManager()
    if plan_id is not None:
        plan = manager.filter(id=plan_id).first()
        if plan is None:
            raise RecoveryPlanNotFoundError(f"Recovery plan {plan_id} not found.")
        return plan
    plan = manager.resolve_default_for_mode(mode=mode)
    if plan is None:
        raise RecoveryPlanNotFoundError(f"No recovery plan configured for mode '{mode}'.")
    return plan


def _serialize_plan(plan: Any) -> dict[str, Any]:
    return {"id": plan.id, "name": plan.name, "mode": plan.mode, "target_tenant_id": plan.target_tenant_id, "target": plan.target, "rto_minutes": plan.rto_minutes, "rpo_minutes": plan.rpo_minutes, "is_enabled": plan.is_enabled, "is_default": plan.is_default, "is_primary": plan.is_primary, "last_drilled_at": plan.last_drilled_at.isoformat() if plan.last_drilled_at else None}


def _serialize_restore_job(job: Any) -> dict[str, Any]:
    return {"id": job.id, "mode": job.mode, "status": job.status, "source_backup_id": job.source_backup_id, "target_tenant_id": job.target_tenant_id, "target": job.target, "target_database": job.target_database, "started_at": job.started_at.isoformat() if job.started_at else None, "completed_at": job.completed_at.isoformat() if job.completed_at else None, "promoted_at": job.promoted_at.isoformat() if job.promoted_at else None, "error_message": job.error_message}