# apps/reporting/services/saved_report/saved_report_service.py
from django.db import transaction

from apps.reporting.exceptions import (
    ReportingPermissionDenied,
    ReportingSavedReportNotFound,
)
from apps.reporting.models import SavedReportDefinition
from apps.reporting.services._context import current_actor
from apps.reporting.services.access.guard import ReportingGuard, assert_saved_report_owner
from apps.reporting.services.access.resolver import resolve_definition
from apps.reporting.services.audit import ReportingAudit
from apps.reporting.services.execution import report_executor
from apps.reporting.validators import (
    validate_report_description,
    validate_report_key,
    validate_saved_report_name,
    validate_saved_report_visibility,
)

__all__ = [
    "create",
    "update",
    "delete",
    "restore",
    "get",
    "list_saved",
    "share",
    "unshare",
    "set_default",
    "run",
    "record_run",
]


def _resolve_user(actor):
    if actor is None:
        return None
    user = getattr(actor, "user", None)
    if user is not None and hasattr(user, "_meta"):
        return user
    if hasattr(actor, "_meta"):
        return actor
    user_id = getattr(actor, "user_id", None)
    if not user_id:
        return None
    from django.contrib.auth import get_user_model
    try:
        return get_user_model().objects.filter(pk=user_id).first()
    except Exception:
        return None


def get(scope, saved_report_id):
    ReportingGuard.assert_scope(scope)
    ReportingGuard.assert_actor_can_view(current_actor(), scope)
    saved = SavedReportDefinition.objects.for_scope(scope).filter(pk=saved_report_id).first()
    if saved is None:
        raise ReportingSavedReportNotFound("Saved report not found.", details={"saved_report_id": str(saved_report_id)})
    return saved


def list_saved(scope, *, report_key=None, category=None, visibility=None, owner_id=None, include_shared=True):
    ReportingGuard.assert_scope(scope)
    ReportingGuard.assert_actor_can_view(current_actor(), scope)
    qs = SavedReportDefinition.objects.for_scope(scope)
    if report_key:
        qs = qs.filter(report_key=report_key)
    if category:
        qs = qs.filter(category=category)
    if visibility:
        qs = qs.filter(visibility=visibility)
    if owner_id:
        qs = qs.filter(owner_id=owner_id)
    elif include_shared:
        qs = qs.filter(owner__isnull=False)
    return qs.order_by("-created_at", "-id")


@transaction.atomic
def create(scope, *, report_key, name, description="", category="", visibility="private", parameters=None, filters=None, is_default=False, shared_with_roles=None, actor=None):
    ReportingGuard.assert_scope(scope)
    actor = actor or current_actor()
    ReportingGuard.assert_actor_can_view(actor, scope)
    ReportingGuard.assert_policy(actor, "reporting.saved_report.create")
    validate_report_key(report_key)
    validate_saved_report_name(name)
    validate_report_description(description)
    validate_saved_report_visibility(visibility)
    definition = resolve_definition(report_key)
    saved = SavedReportDefinition.objects.create(
        tenant=scope.tenant,
        owner=_resolve_user(actor),
        report_key=report_key,
        name=name,
        description=description or "",
        category=category or definition.category or "",
        visibility=visibility,
        parameters=parameters or None,
        filters=filters or None,
        is_default=bool(is_default),
        shared_with_roles=shared_with_roles or None,
    )
    ReportingAudit.record_saved_report(
        saved_report=saved,
        actor=actor,
        tenant=scope.tenant,
        event_code="reporting.saved_report_created",
    )
    return saved


@transaction.atomic
def update(scope, saved_report_id, *, name=None, description=None, category=None, visibility=None, parameters=None, filters=None, is_default=None, shared_with_roles=None, actor=None):
    ReportingGuard.assert_scope(scope)
    actor = actor or current_actor()
    ReportingGuard.assert_actor_can_view(actor, scope)
    saved = get(scope, saved_report_id)
    assert_saved_report_owner(actor, saved)
    ReportingGuard.assert_policy(actor, "reporting.saved_report.update")
    fields = []
    if name is not None:
        validate_saved_report_name(name)
        saved.name = name
        fields.append("name")
    if description is not None:
        validate_report_description(description)
        saved.description = description
        fields.append("description")
    if category is not None:
        saved.category = category
        fields.append("category")
    if visibility is not None:
        validate_saved_report_visibility(visibility)
        saved.visibility = visibility
        fields.append("visibility")
    if parameters is not None:
        saved.parameters = parameters
        fields.append("parameters")
    if filters is not None:
        saved.filters = filters
        fields.append("filters")
    if is_default is not None:
        saved.is_default = bool(is_default)
        fields.append("is_default")
    if shared_with_roles is not None:
        saved.shared_with_roles = shared_with_roles
        fields.append("shared_with_roles")
    if fields:
        fields.append("updated_at")
        saved.save(update_fields=fields)
        ReportingAudit.record_saved_report(
            saved_report=saved,
            actor=actor,
            tenant=scope.tenant,
            event_code="reporting.saved_report_updated",
        )
    return saved


@transaction.atomic
def delete(scope, saved_report_id, *, actor=None):
    ReportingGuard.assert_scope(scope)
    actor = actor or current_actor()
    ReportingGuard.assert_actor_can_view(actor, scope)
    saved = get(scope, saved_report_id)
    assert_saved_report_owner(actor, saved)
    ReportingGuard.assert_policy(actor, "reporting.saved_report.delete")
    saved.soft_delete(by=_resolve_user(actor))
    ReportingAudit.record_saved_report(
        saved_report=saved,
        actor=actor,
        tenant=scope.tenant,
        event_code="reporting.saved_report_deleted",
    )
    return True


@transaction.atomic
def restore(scope, saved_report_id, *, actor=None):
    ReportingGuard.assert_scope(scope)
    actor = actor or current_actor()
    ReportingGuard.assert_actor_can_view(actor, scope)
    saved = SavedReportDefinition.objects.for_scope(scope).filter(pk=saved_report_id).first()
    if saved is None:
        raise ReportingSavedReportNotFound("Saved report not found.", details={"saved_report_id": str(saved_report_id)})
    assert_saved_report_owner(actor, saved)
    saved.restore()
    ReportingAudit.record_saved_report(
        saved_report=saved,
        actor=actor,
        tenant=scope.tenant,
        event_code="reporting.saved_report_restored",
    )
    return saved


@transaction.atomic
def share(scope, saved_report_id, *, roles=None, actor=None):
    ReportingGuard.assert_scope(scope)
    actor = actor or current_actor()
    ReportingGuard.assert_actor_can_view(actor, scope)
    ReportingGuard.assert_policy(actor, "reporting.saved_report.share")
    saved = get(scope, saved_report_id)
    saved.visibility = "role" if roles else "tenant"
    saved.shared_with_roles = list(roles) if roles else None
    saved.save(update_fields=["visibility", "shared_with_roles", "updated_at"])
    ReportingAudit.record_saved_report(
        saved_report=saved,
        actor=actor,
        tenant=scope.tenant,
        event_code="reporting.saved_report_shared",
        metadata={"roles": saved.shared_with_roles},
    )
    return saved


@transaction.atomic
def unshare(scope, saved_report_id, *, actor=None):
    ReportingGuard.assert_scope(scope)
    actor = actor or current_actor()
    ReportingGuard.assert_actor_can_view(actor, scope)
    ReportingGuard.assert_policy(actor, "reporting.saved_report.share")
    saved = get(scope, saved_report_id)
    saved.visibility = "private"
    saved.shared_with_roles = None
    saved.save(update_fields=["visibility", "shared_with_roles", "updated_at"])
    ReportingAudit.record_saved_report(
        saved_report=saved,
        actor=actor,
        tenant=scope.tenant,
        event_code="reporting.saved_report_unshared",
    )
    return saved


@transaction.atomic
def set_default(scope, saved_report_id, *, actor=None):
    ReportingGuard.assert_scope(scope)
    actor = actor or current_actor()
    ReportingGuard.assert_actor_can_view(actor, scope)
    saved = get(scope, saved_report_id)
    assert_saved_report_owner(actor, saved)
    SavedReportDefinition.objects.for_scope(scope).filter(owner_id=saved.owner_id, report_key=saved.report_key, is_default=True).exclude(pk=saved.pk).update(is_default=False)
    saved.is_default = True
    saved.save(update_fields=["is_default", "updated_at"])
    ReportingAudit.record_saved_report(
        saved_report=saved,
        actor=actor,
        tenant=scope.tenant,
        event_code="reporting.saved_report_updated",
        metadata={"is_default": True},
    )
    return saved

def run(scope, saved_report_id, *, actor=None):
    ReportingGuard.assert_scope(scope)
    actor = actor or current_actor()
    ReportingGuard.assert_actor_can_view(actor, scope)
    saved = get(scope, saved_report_id)
    result = report_executor.run_report(
        scope,
        saved.report_key,
        params=saved.parameters or {},
        actor=actor,
        record=True,
        audit=True,
    )
    record_run(saved, actor=actor)
    ReportingAudit.record_saved_report(
        saved_report=saved,
        actor=actor,
        tenant=scope.tenant,
        event_code="reporting.saved_report_run",
    )
    return result


@transaction.atomic
def record_run(saved_report, *, actor=None):
    saved_report.record_run()
    return saved_report