from __future__ import annotations

from typing import Any

from django.utils import timezone

from apps.configs.constants import RiskSeverity, RiskStatus
from apps.configs.querysets.base import SoftDeleteQuerySet, TimestampedQuerySet


class RiskQuerySet(SoftDeleteQuerySet):
    def open(self) -> "RiskQuerySet":
        return self.filter(status=RiskStatus.OPEN.value)

    def mitigating(self) -> "RiskQuerySet":
        return self.filter(status=RiskStatus.MITIGATING.value)

    def mitigated(self) -> "RiskQuerySet":
        return self.filter(status=RiskStatus.MITIGATED.value)

    def accepted(self) -> "RiskQuerySet":
        return self.filter(status=RiskStatus.ACCEPTED.value)

    def closed(self) -> "RiskQuerySet":
        return self.filter(status=RiskStatus.CLOSED.value)

    def active(self) -> "RiskQuerySet":
        return self.filter(status__in=(RiskStatus.OPEN.value, RiskStatus.MITIGATING.value))

    def resolved(self) -> "RiskQuerySet":
        return self.filter(status__in=(RiskStatus.MITIGATED.value, RiskStatus.ACCEPTED.value, RiskStatus.CLOSED.value))

    def by_category(self, category: str) -> "RiskQuerySet":
        return self.filter(category=category)

    def security(self) -> "RiskQuerySet":
        return self.by_category("security")

    def availability(self) -> "RiskQuerySet":
        return self.by_category("availability")

    def data_integrity(self) -> "RiskQuerySet":
        return self.by_category("data_integrity")

    def compliance(self) -> "RiskQuerySet":
        return self.by_category("compliance")

    def operational(self) -> "RiskQuerySet":
        return self.by_category("operational")

    def tenant_isolation(self) -> "RiskQuerySet":
        return self.by_category("tenant_isolation")

    def capacity(self) -> "RiskQuerySet":
        return self.by_category("capacity")

    def recovery(self) -> "RiskQuerySet":
        return self.by_category("recovery")

    def by_severity(self, severity: str) -> "RiskQuerySet":
        return self.filter(severity=severity)

    def low(self) -> "RiskQuerySet":
        return self.by_severity(RiskSeverity.LOW.value)

    def medium(self) -> "RiskQuerySet":
        return self.by_severity(RiskSeverity.MEDIUM.value)

    def high(self) -> "RiskQuerySet":
        return self.by_severity(RiskSeverity.HIGH.value)

    def critical(self) -> "RiskQuerySet":
        return self.by_severity(RiskSeverity.CRITICAL.value)

    def high_or_critical(self) -> "RiskQuerySet":
        return self.filter(severity__in=(RiskSeverity.HIGH.value, RiskSeverity.CRITICAL.value))

    def by_score_range(self, minimum: int, maximum: int) -> "RiskQuerySet":
        return self.filter(score__gte=minimum, score__lte=maximum)

    def above_score(self, minimum: int) -> "RiskQuerySet":
        return self.filter(score__gte=minimum)

    def by_owner(self, owner_id: str) -> "RiskQuerySet":
        if not owner_id:
            return self.none()
        return self.filter(owner_id=owner_id)

    def by_signal_type(self, signal_type: str) -> "RiskQuerySet":
        return self.filter(signal_type=signal_type)

    def auto_generated(self) -> "RiskQuerySet":
        return self.filter(is_auto_generated=True)

    def manual(self) -> "RiskQuerySet":
        return self.filter(is_auto_generated=False)

    def review_due(self, moment: Any = None) -> "RiskQuerySet":
        reference = moment or timezone.now()
        return self.active().filter(review_at__isnull=False, review_at__lte=reference)

    def review_overdue(self, moment: Any = None) -> "RiskQuerySet":
        reference = moment or timezone.now()
        return self.active().filter(review_at__isnull=False, review_at__lt=reference)

    def auto_close_candidates(self, *, days: int) -> "RiskQuerySet":
        cutoff = timezone.now() - timezone.timedelta(days=days)
        return self.mitigated().filter(mitigated_at__isnull=False, mitigated_at__lt=cutoff)

    def ordered_by_score(self) -> "RiskQuerySet":
        return self.order_by("-score", "-created_at", "-id")

    def ordered_for_triage(self) -> "RiskQuerySet":
        return self.active().order_by("-score", "review_at", "created_at")

    def latest(self) -> Any:
        return self.order_by("-created_at", "-id").first()


class RiskSignalQuerySet(TimestampedQuerySet):
    def by_type(self, signal_type: str) -> "RiskSignalQuerySet":
        return self.filter(signal_type=signal_type)

    def by_risk(self, risk_id: int) -> "RiskSignalQuerySet":
        return self.filter(risk_id=risk_id)

    def active(self) -> "RiskSignalQuerySet":
        return self.filter(is_active=True)

    def resolved(self) -> "RiskSignalQuerySet":
        return self.filter(is_active=False)

    def by_severity(self, severity: str) -> "RiskSignalQuerySet":
        return self.filter(severity=severity)

    def critical(self) -> "RiskSignalQuerySet":
        return self.by_severity(RiskSeverity.CRITICAL.value)

    def raised_since(self, moment: Any) -> "RiskSignalQuerySet":
        return self.filter(raised_at__gte=moment)

    def raised_between(self, start: Any, end: Any) -> "RiskSignalQuerySet":
        return self.filter(raised_at__gte=start, raised_at__lte=end)

    def latest(self) -> Any:
        return self.order_by("-raised_at", "-id").first()

    def latest_for_type(self, signal_type: str) -> Any:
        return self.by_type(signal_type).order_by("-raised_at", "-id").first()

    def latest_per_type(self) -> list[Any]:
        from django.db.models import OuterRef, Subquery

        latest = RiskSignalQuerySet(self.model, using=self._db).filter(signal_type=OuterRef("signal_type")).order_by("-raised_at", "-id").values("id")[:1]
        return list(self.filter(id=Subquery(latest)))

    def deduplicate_by_type(self) -> list[Any]:
        seen: set[str] = set()
        results: list[Any] = []
        for signal in self.order_by("-raised_at", "-id"):
            key = signal.signal_type
            if key not in seen:
                seen.add(key)
                results.append(signal)
        return results

    def for_correlation(self, correlation_id: str) -> "RiskSignalQuerySet":
        if not correlation_id:
            return self.none()
        return self.filter(correlation_id=correlation_id)

    def prune_before(self, cutoff: Any) -> int:
        return self.resolved().filter(created_at__lt=cutoff).delete()[0]


class RiskAssessmentQuerySet(TimestampedQuerySet):
    def latest(self) -> Any:
        return self.order_by("-assessed_at", "-id").first()

    def by_status(self, status: str) -> "RiskAssessmentQuerySet":
        return self.filter(status=status)

    def completed(self) -> "RiskAssessmentQuerySet":
        return self.by_status("completed")

    def running(self) -> "RiskAssessmentQuerySet":
        return self.by_status("running")

    def failed(self) -> "RiskAssessmentQuerySet":
        return self.by_status("failed")

    def assessed_since(self, moment: Any) -> "RiskAssessmentQuerySet":
        return self.filter(assessed_at__gte=moment)

    def assessed_between(self, start: Any, end: Any) -> "RiskAssessmentQuerySet":
        return self.filter(assessed_at__gte=start, assessed_at__lte=end)

    def by_trigger(self, trigger: str) -> "RiskAssessmentQuerySet":
        return self.filter(trigger=trigger)

    def scheduled(self) -> "RiskAssessmentQuerySet":
        return self.by_trigger("scheduled")

    def manual(self) -> "RiskAssessmentQuerySet":
        return self.by_trigger("manual")

    def triggered_by_event(self) -> "RiskAssessmentQuerySet":
        return self.by_trigger("event")

    def high_posture(self) -> "RiskAssessmentQuerySet":
        return self.filter(overall_severity__in=(RiskSeverity.HIGH.value, RiskSeverity.CRITICAL.value))

    def posture_changed(self) -> "RiskAssessmentQuerySet":
        return self.filter(posture_changed=True)

    def with_open_risks(self) -> "RiskAssessmentQuerySet":
        return self.filter(open_risk_count__gt=0)

    def ordered_newest(self) -> "RiskAssessmentQuerySet":
        return self.order_by("-assessed_at", "-id")

    def prune_before(self, cutoff: Any) -> int:
        return self.filter(assessed_at__lt=cutoff).delete()[0]


class MitigationActionQuerySet(TimestampedQuerySet):
    def by_risk(self, risk_id: int) -> "MitigationActionQuerySet":
        return self.filter(risk_id=risk_id)

    def open(self) -> "MitigationActionQuerySet":
        return self.filter(status="open")

    def in_progress(self) -> "MitigationActionQuerySet":
        return self.filter(status="in_progress")

    def completed(self) -> "MitigationActionQuerySet":
        return self.filter(status="completed")

    def cancelled(self) -> "MitigationActionQuerySet":
        return self.filter(status="cancelled")

    def active(self) -> "MitigationActionQuerySet":
        return self.filter(status__in=("open", "in_progress"))

    def by_owner(self, owner_id: str) -> "MitigationActionQuerySet":
        if not owner_id:
            return self.none()
        return self.filter(owner_id=owner_id)

    def overdue(self, moment: Any = None) -> "MitigationActionQuerySet":
        reference = moment or timezone.now()
        return self.active().filter(due_at__isnull=False, due_at__lt=reference)

    def due_soon(self, *, days: int) -> "MitigationActionQuerySet":
        cutoff = timezone.now() + timezone.timedelta(days=days)
        return self.active().filter(due_at__isnull=False, due_at__lte=cutoff)

    def completed_since(self, moment: Any) -> "MitigationActionQuerySet":
        return self.completed().filter(completed_at__gte=moment)

    def for_risk_active(self, risk_id: int) -> "MitigationActionQuerySet":
        return self.by_risk(risk_id).active()

    def ordered_by_due(self) -> "MitigationActionQuerySet":
        return self.order_by("due_at", "created_at", "id")