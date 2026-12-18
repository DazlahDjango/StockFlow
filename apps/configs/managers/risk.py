from __future__ import annotations

from typing import Any

from django.utils import timezone

from apps.configs.constants import ConfigDefaults, RiskSeverity, RiskStatus
from apps.configs.managers.base import SoftDeleteDomainManagerBase, TimestampedManagerBase
from apps.configs.querysets.risk import MitigationActionQuerySet, RiskAssessmentQuerySet, RiskQuerySet, RiskSignalQuerySet


class RiskManager(SoftDeleteDomainManagerBase):
    def get_queryset(self) -> RiskQuerySet:
        return RiskQuerySet(self.model, using=self._db)

    def open(self) -> RiskQuerySet:
        return self.get_queryset().open()

    def mitigating(self) -> RiskQuerySet:
        return self.get_queryset().mitigating()

    def mitigated(self) -> RiskQuerySet:
        return self.get_queryset().mitigated()

    def accepted(self) -> RiskQuerySet:
        return self.get_queryset().accepted()

    def closed(self) -> RiskQuerySet:
        return self.get_queryset().closed()

    def active(self) -> RiskQuerySet:
        return self.get_queryset().active()

    def resolved(self) -> RiskQuerySet:
        return self.get_queryset().resolved()

    def by_category(self, category: str) -> RiskQuerySet:
        return self.get_queryset().by_category(category)

    def security(self) -> RiskQuerySet:
        return self.get_queryset().security()

    def availability(self) -> RiskQuerySet:
        return self.get_queryset().availability()

    def data_integrity(self) -> RiskQuerySet:
        return self.get_queryset().data_integrity()

    def compliance(self) -> RiskQuerySet:
        return self.get_queryset().compliance()

    def operational(self) -> RiskQuerySet:
        return self.get_queryset().operational()

    def tenant_isolation(self) -> RiskQuerySet:
        return self.get_queryset().tenant_isolation()

    def capacity(self) -> RiskQuerySet:
        return self.get_queryset().capacity()

    def recovery(self) -> RiskQuerySet:
        return self.get_queryset().recovery()

    def by_severity(self, severity: str) -> RiskQuerySet:
        return self.get_queryset().by_severity(severity)

    def low(self) -> RiskQuerySet:
        return self.get_queryset().low()

    def medium(self) -> RiskQuerySet:
        return self.get_queryset().medium()

    def high(self) -> RiskQuerySet:
        return self.get_queryset().high()

    def critical(self) -> RiskQuerySet:
        return self.get_queryset().critical()

    def high_or_critical(self) -> RiskQuerySet:
        return self.get_queryset().high_or_critical()

    def by_score_range(self, minimum: int, maximum: int) -> RiskQuerySet:
        return self.get_queryset().by_score_range(minimum, maximum)

    def above_score(self, minimum: int) -> RiskQuerySet:
        return self.get_queryset().above_score(minimum)

    def by_owner(self, owner_id: str) -> RiskQuerySet:
        return self.get_queryset().by_owner(owner_id)

    def by_signal_type(self, signal_type: str) -> RiskQuerySet:
        return self.get_queryset().by_signal_type(signal_type)

    def auto_generated(self) -> RiskQuerySet:
        return self.get_queryset().auto_generated()

    def manual(self) -> RiskQuerySet:
        return self.get_queryset().manual()

    def review_due(self, moment: Any = None) -> RiskQuerySet:
        return self.get_queryset().review_due(moment=moment)

    def review_overdue(self, moment: Any = None) -> RiskQuerySet:
        return self.get_queryset().review_overdue(moment=moment)

    def auto_close_candidates(self, *, days: int) -> RiskQuerySet:
        return self.get_queryset().auto_close_candidates(days=days)

    def ordered_by_score(self) -> RiskQuerySet:
        return self.get_queryset().ordered_by_score()

    def ordered_for_triage(self) -> RiskQuerySet:
        return self.get_queryset().ordered_for_triage()

    def latest(self) -> Any:
        return self.get_queryset().latest()

    def create_risk(self, *, category: str, title: str, likelihood: int, impact: int, defaults: dict[str, Any] | None = None) -> Any:
        from apps.configs.utils import classify_risk_severity, score_risk

        payload = {"category": category, "title": title, "likelihood": likelihood, "impact": impact, "score": score_risk(likelihood, impact), "severity": classify_risk_severity(score_risk(likelihood, impact)), "status": RiskStatus.OPEN.value}
        if defaults:
            payload.update(defaults)
        return self.create(**payload)

    def resolve_for_signal(self, signal_type: str) -> Any:
        return self.active().by_signal_type(signal_type).ordered_by_score().first()

    def upsert_from_signal(self, *, signal_type: str, category: str, title: str, likelihood: int, impact: int, defaults: dict[str, Any] | None = None) -> tuple[Any, bool]:
        existing = self.resolve_for_signal(signal_type)
        if existing is not None:
            return existing, False
        payload = {"signal_type": signal_type, "is_auto_generated": True}
        if defaults:
            payload.update(defaults)
        return self.create_risk(category=category, title=title, likelihood=likelihood, impact=impact, defaults=payload), True

    def mark_mitigating(self, risk_id: int) -> int:
        return self.filter(id=risk_id).update(status=RiskStatus.MITIGATING.value)

    def mark_mitigated(self, risk_id: int) -> int:
        return self.filter(id=risk_id).update(status=RiskStatus.MITIGATED.value, mitigated_at=timezone.now())

    def mark_accepted(self, risk_id: int) -> int:
        return self.filter(id=risk_id).update(status=RiskStatus.ACCEPTED.value)

    def mark_closed(self, risk_id: int, *, reason: str = "") -> int:
        return self.filter(id=risk_id).update(status=RiskStatus.CLOSED.value, closed_at=timezone.now(), closure_reason=reason)

    def update_score(self, risk_id: int, *, likelihood: int, impact: int) -> int:
        from apps.configs.utils import classify_risk_severity, score_risk

        score = score_risk(likelihood, impact)
        return self.filter(id=risk_id).update(likelihood=likelihood, impact=impact, score=score, severity=classify_risk_severity(score))

    def posture_summary(self) -> dict[str, Any]:
        active = self.active()
        total_active = active.count()
        critical = active.critical().count()
        high = active.high().count()
        if critical:
            posture = RiskSeverity.CRITICAL.value
        elif high:
            posture = RiskSeverity.HIGH.value
        elif active.medium().exists():
            posture = RiskSeverity.MEDIUM.value
        elif total_active:
            posture = RiskSeverity.LOW.value
        else:
            posture = RiskSeverity.LOW.value
        return {"posture": posture, "active_count": total_active, "critical_count": critical, "high_count": high}

    def auto_close_resolved(self) -> int:
        return self.auto_close_candidates(days=ConfigDefaults.RISK_AUTO_CLOSE_DAYS).update(status=RiskStatus.CLOSED.value, closed_at=timezone.now(), closure_reason="auto_closed")


class RiskSignalManager(TimestampedManagerBase):
    def get_queryset(self) -> RiskSignalQuerySet:
        return RiskSignalQuerySet(self.model, using=self._db)

    def by_type(self, signal_type: str) -> RiskSignalQuerySet:
        return self.get_queryset().by_type(signal_type)

    def by_risk(self, risk_id: int) -> RiskSignalQuerySet:
        return self.get_queryset().by_risk(risk_id)

    def active(self) -> RiskSignalQuerySet:
        return self.get_queryset().active()

    def resolved(self) -> RiskSignalQuerySet:
        return self.get_queryset().resolved()

    def by_severity(self, severity: str) -> RiskSignalQuerySet:
        return self.get_queryset().by_severity(severity)

    def critical(self) -> RiskSignalQuerySet:
        return self.get_queryset().critical()

    def raised_since(self, moment: Any) -> RiskSignalQuerySet:
        return self.get_queryset().raised_since(moment)

    def raised_between(self, start: Any, end: Any) -> RiskSignalQuerySet:
        return self.get_queryset().raised_between(start, end)

    def latest(self) -> Any:
        return self.get_queryset().latest()

    def latest_for_type(self, signal_type: str) -> Any:
        return self.get_queryset().latest_for_type(signal_type)

    def latest_per_type(self) -> list[Any]:
        return self.get_queryset().latest_per_type()

    def deduplicate_by_type(self) -> list[Any]:
        return self.get_queryset().deduplicate_by_type()

    def for_correlation(self, correlation_id: str) -> RiskSignalQuerySet:
        return self.get_queryset().for_correlation(correlation_id)

    def prune_before(self, cutoff: Any) -> int:
        return self.get_queryset().prune_before(cutoff)

    def raise_signal(self, *, signal_type: str, severity: str, defaults: dict[str, Any] | None = None) -> Any:
        payload = {"signal_type": signal_type, "severity": severity, "is_active": True, "raised_at": timezone.now()}
        if defaults:
            payload.update(defaults)
        return self.create(**payload)

    def resolve_signal(self, signal_id: int, *, resolved_at: Any = None) -> int:
        return self.filter(id=signal_id).update(is_active=False, resolved_at=resolved_at or timezone.now())

    def resolve_all_for_type(self, signal_type: str) -> int:
        return self.active().by_type(signal_type).update(is_active=False, resolved_at=timezone.now())

    def active_types(self) -> list[str]:
        return list(self.active().values_list("signal_type", flat=True).distinct())


class RiskAssessmentManager(TimestampedManagerBase):
    def get_queryset(self) -> RiskAssessmentQuerySet:
        return RiskAssessmentQuerySet(self.model, using=self._db)

    def latest(self) -> Any:
        return self.get_queryset().latest()

    def by_status(self, status: str) -> RiskAssessmentQuerySet:
        return self.get_queryset().by_status(status)

    def completed(self) -> RiskAssessmentQuerySet:
        return self.get_queryset().completed()

    def running(self) -> RiskAssessmentQuerySet:
        return self.get_queryset().running()

    def failed(self) -> RiskAssessmentQuerySet:
        return self.get_queryset().failed()

    def assessed_since(self, moment: Any) -> RiskAssessmentQuerySet:
        return self.get_queryset().assessed_since(moment)

    def assessed_between(self, start: Any, end: Any) -> RiskAssessmentQuerySet:
        return self.get_queryset().assessed_between(start, end)

    def by_trigger(self, trigger: str) -> RiskAssessmentQuerySet:
        return self.get_queryset().by_trigger(trigger)

    def scheduled(self) -> RiskAssessmentQuerySet:
        return self.get_queryset().scheduled()

    def manual(self) -> RiskAssessmentQuerySet:
        return self.get_queryset().manual()

    def triggered_by_event(self) -> RiskAssessmentQuerySet:
        return self.get_queryset().triggered_by_event()

    def high_posture(self) -> RiskAssessmentQuerySet:
        return self.get_queryset().high_posture()

    def posture_changed(self) -> RiskAssessmentQuerySet:
        return self.get_queryset().posture_changed()

    def with_open_risks(self) -> RiskAssessmentQuerySet:
        return self.get_queryset().with_open_risks()

    def ordered_newest(self) -> RiskAssessmentQuerySet:
        return self.get_queryset().ordered_newest()

    def prune_before(self, cutoff: Any) -> int:
        return self.get_queryset().prune_before(cutoff)

    def create_assessment(self, *, trigger: str, defaults: dict[str, Any] | None = None) -> Any:
        payload = {"trigger": trigger, "status": "running", "assessed_at": timezone.now()}
        if defaults:
            payload.update(defaults)
        return self.create(**payload)

    def complete_assessment(self, assessment_id: int, *, overall_severity: str, open_risk_count: int, defaults: dict[str, Any] | None = None) -> int:
        payload = {"status": "completed", "overall_severity": overall_severity, "open_risk_count": open_risk_count, "completed_at": timezone.now()}
        if defaults:
            payload.update(defaults)
        return self.filter(id=assessment_id).update(**payload)

    def fail_assessment(self, assessment_id: int, *, error: str) -> int:
        return self.filter(id=assessment_id).update(status="failed", error_message=error, completed_at=timezone.now())

    def latest_completed_severity(self) -> str | None:
        latest = self.completed().order_by("-assessed_at", "-id").first()
        return latest.overall_severity if latest is not None else None

    def severity_trend_since(self, moment: Any) -> list[tuple[str, int]]:
        from django.db.models import Count

        return list(self.assessed_since(moment).values_list("overall_severity").annotate(total=Count("id")))


class MitigationActionManager(TimestampedManagerBase):
    def get_queryset(self) -> MitigationActionQuerySet:
        return MitigationActionQuerySet(self.model, using=self._db)

    def by_risk(self, risk_id: int) -> MitigationActionQuerySet:
        return self.get_queryset().by_risk(risk_id)

    def open(self) -> MitigationActionQuerySet:
        return self.get_queryset().open()

    def in_progress(self) -> MitigationActionQuerySet:
        return self.get_queryset().in_progress()

    def completed(self) -> MitigationActionQuerySet:
        return self.get_queryset().completed()

    def cancelled(self) -> MitigationActionQuerySet:
        return self.get_queryset().cancelled()

    def active(self) -> MitigationActionQuerySet:
        return self.get_queryset().active()

    def by_owner(self, owner_id: str) -> MitigationActionQuerySet:
        return self.get_queryset().by_owner(owner_id)

    def overdue(self, moment: Any = None) -> MitigationActionQuerySet:
        return self.get_queryset().overdue(moment=moment)

    def due_soon(self, *, days: int) -> MitigationActionQuerySet:
        return self.get_queryset().due_soon(days=days)

    def completed_since(self, moment: Any) -> MitigationActionQuerySet:
        return self.get_queryset().completed_since(moment)

    def for_risk_active(self, risk_id: int) -> MitigationActionQuerySet:
        return self.get_queryset().for_risk_active(risk_id)

    def ordered_by_due(self) -> MitigationActionQuerySet:
        return self.get_queryset().ordered_by_due()

    def add_action(self, *, risk_id: int, title: str, defaults: dict[str, Any] | None = None) -> Any:
        payload = {"risk_id": risk_id, "title": title, "status": "open"}
        if defaults:
            payload.update(defaults)
        return self.create(**payload)

    def start_action(self, action_id: int) -> int:
        return self.filter(id=action_id).update(status="in_progress", started_at=timezone.now())

    def complete_action(self, action_id: int, *, outcome: str = "") -> int:
        return self.filter(id=action_id).update(status="completed", completed_at=timezone.now(), outcome=outcome)

    def cancel_action(self, action_id: int, *, reason: str = "") -> int:
        return self.filter(id=action_id).update(status="cancelled", cancelled_at=timezone.now(), outcome=reason)

    def has_active_for_risk(self, risk_id: int) -> bool:
        return self.for_risk_active(risk_id).exists()

    def overdue_count_for_risk(self, risk_id: int) -> int:
        return self.by_risk(risk_id).overdue().count()