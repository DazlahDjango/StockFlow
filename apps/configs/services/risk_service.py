from __future__ import annotations

from typing import Any

from django.utils import timezone

from apps.configs.access.actor import ConfigsActor
from apps.configs.access.policies import assert_can_perform_action
from apps.configs.constants import AuditAction, ConfigDefaults, RiskCategory, RiskSeverity, RiskSignalType, RiskStatus
from apps.configs.exceptions import RiskAssessmentError, RiskNotFoundError, RiskScoringError
from apps.configs.managers.risk import MitigationActionManager, RiskAssessmentManager, RiskManager, RiskSignalManager
from apps.configs.services.audit import emit_success
from apps.configs.utils import classify_risk_severity, now, score_risk


def create_risk(*, category: str, title: str, likelihood: int, impact: int, actor: ConfigsActor, description: str = "", owner_id: str = "", signal_type: str = "", review_at: Any = None) -> dict[str, Any]:
    assert_can_perform_action(actor, AuditAction.RISK_CREATED.value)
    _validate_scoring(likelihood=likelihood, impact=impact)
    risk = RiskManager().create_risk(category=category, title=title, likelihood=likelihood, impact=impact, defaults={"description": description, "owner_id": owner_id, "signal_type": signal_type, "review_at": review_at, "status": RiskStatus.OPEN.value})
    emit_success(actor=actor, action=AuditAction.RISK_CREATED.value, target_type="risk", target_id=str(risk.id), parameters={"category": category, "severity": risk.severity, "score": risk.score})
    return _serialize_risk(risk)


def _validate_scoring(*, likelihood: int, impact: int) -> None:
    if not (ConfigDefaults.RISK_SCORE_LIKELIHOOD_MIN <= likelihood <= ConfigDefaults.RISK_SCORE_LIKELIHOOD_MAX):
        raise RiskScoringError("Likelihood out of range.")
    if not (ConfigDefaults.RISK_SCORE_IMPACT_MIN <= impact <= ConfigDefaults.RISK_SCORE_IMPACT_MAX):
        raise RiskScoringError("Impact out of range.")


def update_risk(*, risk_id: int, actor: ConfigsActor, **fields: Any) -> dict[str, Any]:
    assert_can_perform_action(actor, AuditAction.RISK_UPDATED.value)
    manager = RiskManager()
    risk = manager.filter(id=risk_id).first()
    if risk is None:
        raise RiskNotFoundError(f"Risk {risk_id} not found.")
    payload: dict[str, Any] = {}
    for key in ("title", "description", "owner_id", "review_at", "mitigation_notes"):
        if key in fields:
            payload[key] = fields[key]
    if "likelihood" in fields or "impact" in fields:
        likelihood = fields.get("likelihood", risk.likelihood)
        impact = fields.get("impact", risk.impact)
        _validate_scoring(likelihood=likelihood, impact=impact)
        score = score_risk(likelihood, impact)
        payload.update({"likelihood": likelihood, "impact": impact, "score": score, "severity": classify_risk_severity(score)})
    if payload:
        manager.filter(id=risk_id).update(**payload)
    emit_success(actor=actor, action=AuditAction.RISK_UPDATED.value, target_type="risk", target_id=str(risk_id), parameters={"fields": list(payload.keys())})
    return _serialize_risk(manager.filter(id=risk_id).first())


def raise_signal(*, signal_type: str, severity: str, actor: ConfigsActor | None = None, risk_id: int | None = None, details: dict[str, Any] | None = None, correlation_id: str | None = None) -> dict[str, Any]:
    signal = RiskSignalManager().raise_signal(signal_type=signal_type, severity=severity, defaults={"risk_id": risk_id, "details": details or {}, "correlation_id": correlation_id or ""})
    if actor:
        emit_success(actor=actor, action=AuditAction.RISK_SIGNAL_RAISED.value, target_type="risk_signal", target_id=str(signal.id), parameters={"signal_type": signal_type, "severity": severity})
    return _serialize_signal(signal)


def resolve_signal(*, signal_id: int, actor: ConfigsActor) -> dict[str, Any]:
    RiskSignalManager().resolve_signal(signal_id)
    return {"signal_id": signal_id, "resolved": True}


def run_assessment(*, actor: ConfigsActor, trigger: str = "manual") -> dict[str, Any]:
    assert_can_perform_action(actor, AuditAction.RISK_ASSESSED.value)
    manager = RiskAssessmentManager()
    assessment = manager.create_assessment(trigger=trigger)
    try:
        summary = RiskManager().posture_summary()
        overall = summary["posture"]
        open_count = summary["active_count"]
        manager.complete_assessment(assessment.id, overall_severity=overall, open_risk_count=open_count, defaults={"details": summary})
        emit_success(actor=actor, action=AuditAction.RISK_ASSESSED.value, target_type="risk_assessment", target_id=str(assessment.id), parameters={"overall": overall, "open_count": open_count})
        return {"assessment_id": assessment.id, "overall": overall, "open_risk_count": open_count, "posture": summary}
    except Exception as exc:
        manager.fail_assessment(assessment.id, error=str(exc))
        raise RiskAssessmentError(f"Risk assessment failed: {exc}.") from exc


def ingest_signals(*, actor: ConfigsActor | None = None) -> list[dict[str, Any]]:
    from apps.configs.managers.backup import BackupJobManager
    from apps.configs.managers.encryption import EncryptionKeyManager
    from apps.configs.managers.storage import StorageBackendManager
    from apps.configs.services.database import count_pending_migrations

    signals: list[dict[str, Any]] = []
    backup_manager = BackupJobManager()
    latest_verified = backup_manager.latest_verified()
    if latest_verified is None:
        signals.append(raise_signal(signal_type=RiskSignalType.BACKUP_UNVERIFIED.value, severity=RiskSeverity.HIGH.value, actor=actor))
    else:
        age_days = (now() - latest_verified.verified_at).days if latest_verified.verified_at else 999
        if age_days > 2:
            signals.append(raise_signal(signal_type=RiskSignalType.BACKUP_AGE.value, severity=RiskSeverity.HIGH.value if age_days > 7 else RiskSeverity.MEDIUM.value, actor=actor, details={"age_days": age_days}))
    key_manager = EncryptionKeyManager()
    if key_manager.compromised().exists():
        signals.append(raise_signal(signal_type=RiskSignalType.KEY_COMPROMISED.value, severity=RiskSeverity.CRITICAL.value, actor=actor))
    if key_manager.rotation_overdue().exists():
        signals.append(raise_signal(signal_type=RiskSignalType.KEY_ROTATION_OVERDUE.value, severity=RiskSeverity.HIGH.value, actor=actor))
    storage_manager = StorageBackendManager()
    operational = storage_manager.alive().operational().count()
    if operational == 0:
        signals.append(raise_signal(signal_type=RiskSignalType.STORAGE_UNHEALTHY.value, severity=RiskSeverity.CRITICAL.value, actor=actor))
    elif operational == 1:
        signals.append(raise_signal(signal_type=RiskSignalType.SINGLE_STORAGE_TARGET.value, severity=RiskSeverity.MEDIUM.value, actor=actor))
    pending = count_pending_migrations()
    if pending > 0:
        signals.append(raise_signal(signal_type=RiskSignalType.PENDING_MIGRATIONS.value, severity=RiskSeverity.MEDIUM.value, actor=actor, details={"pending": pending}))
    return signals


def list_risks(*, status: str | None = None, severity: str | None = None, category: str | None = None, limit: int = 100, offset: int = 0) -> dict[str, Any]:
    manager = RiskManager()
    queryset = manager.alive().ordered_by_score()
    if status:
        queryset = queryset.filter(status=status)
    if severity:
        queryset = queryset.by_severity(severity)
    if category:
        queryset = queryset.by_category(category)
    total = queryset.count()
    items = list(queryset[max(0, offset):max(0, offset) + max(1, min(limit, 500))])
    return {"total": total, "count": len(items), "risks": [_serialize_risk(risk) for risk in items]}


def risk_posture() -> dict[str, Any]:
    return RiskManager().posture_summary()


def risk_trend(*, since: Any) -> list[dict[str, Any]]:
    return RiskAssessmentManager().severity_trend_since(since)


def start_mitigation(*, risk_id: int, title: str, actor: ConfigsActor, owner_id: str = "", due_at: Any = None) -> dict[str, Any]:
    assert_can_perform_action(actor, AuditAction.RISK_MITIGATION_ADDED.value)
    action = MitigationActionManager().add_action(risk_id=risk_id, title=title, defaults={"owner_id": owner_id, "due_at": due_at})
    RiskManager().mark_mitigating(risk_id)
    emit_success(actor=actor, action=AuditAction.RISK_MITIGATION_ADDED.value, target_type="mitigation_action", target_id=str(action.id), parameters={"risk_id": risk_id})
    return _serialize_action(action)


def complete_mitigation(*, action_id: int, actor: ConfigsActor, outcome: str = "") -> dict[str, Any]:
    MitigationActionManager().complete_action(action_id, outcome=outcome)
    return {"action_id": action_id, "status": "completed"}


def mark_risk_mitigated(*, risk_id: int, actor: ConfigsActor) -> dict[str, Any]:
    RiskManager().mark_mitigated(risk_id)
    return {"risk_id": risk_id, "status": RiskStatus.MITIGATED.value}


def close_risk(*, risk_id: int, reason: str, actor: ConfigsActor) -> dict[str, Any]:
    RiskManager().mark_closed(risk_id, reason=reason)
    return {"risk_id": risk_id, "status": RiskStatus.CLOSED.value}


def auto_close_risks(*, actor: ConfigsActor) -> int:
    return RiskManager().auto_close_resolved()


def prune_signals(*, older_than_days: int = 90) -> int:
    cutoff = now() - timezone.timedelta(days=older_than_days)
    return RiskSignalManager().prune_before(cutoff)


def _serialize_risk(risk: Any) -> dict[str, Any]:
    return {"id": risk.id, "category": risk.category, "signal_type": risk.signal_type, "title": risk.title, "score": risk.score, "severity": risk.severity, "status": risk.status, "owner_id": risk.owner_id, "likelihood": risk.likelihood, "impact": risk.impact, "is_auto_generated": risk.is_auto_generated, "review_at": risk.review_at.isoformat() if risk.review_at else None}


def _serialize_signal(signal: Any) -> dict[str, Any]:
    return {"id": signal.id, "signal_type": signal.signal_type, "severity": signal.severity, "is_active": signal.is_active, "raised_at": signal.raised_at.isoformat() if signal.raised_at else None}


def _serialize_action(action: Any) -> dict[str, Any]:
    return {"id": action.id, "risk_id": action.risk_id, "title": action.title, "status": action.status, "owner_id": action.owner_id, "due_at": action.due_at.isoformat() if action.due_at else None}