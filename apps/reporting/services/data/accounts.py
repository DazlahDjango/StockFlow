# apps/reporting/services/data/accounts.py
from django.db.models import Count, Q
from django.utils import timezone

from apps.reporting.services.data._common import date_bounds, tenant_or_none

__all__ = [
    "get_users",
    "get_users_by_status",
    "get_users_by_type",
    "get_unverified_users",
    "get_locked_users",
    "get_inactive_users",
    "get_never_logged_in_users",
    "get_recent_registrations",
    "get_users_summary",
    "get_sessions",
    "get_sessions_by_user",
    "get_active_sessions_count",
    "get_sessions_summary",
    "get_login_frequency",
    "get_login_attempts",
    "get_login_failures_by_day",
    "get_top_failing_ips",
    "get_login_failures_by_reason",
    "get_login_attempts_summary",
    "get_mfa_devices",
    "get_mfa_adoption_rate",
    "get_mfa_devices_by_type",
    "get_stale_mfa_devices",
    "get_backup_codes_remaining",
    "get_mfa_summary",
    "get_api_keys",
    "get_api_keys_by_status",
    "get_expiring_api_keys",
    "get_unused_api_keys",
    "get_api_keys_by_user",
    "get_api_keys_summary",
    "get_roles",
    "get_role_permissions_map",
    "get_role_usage",
    "get_roles_summary",
    "get_permissions",
    "get_permissions_by_resource",
    "get_orphaned_permissions",
    "get_audit_events",
    "get_audit_events_for_user",
    "get_audit_events_for_target",
    "get_security_audit_events",
    "get_activity_feed",
    "get_audit_summary",
    "get_password_reset_requests",
    "get_password_reset_completion_rate",
    "get_password_history_events",
    "get_email_verifications",
    "get_email_verifications_by_status",
    "get_pending_email_verifications",
    "get_email_verification_summary",
]


def _user_qs(scope):
    from apps.accounts.models import User
    tenant = tenant_or_none(scope)
    if tenant is None:
        return User.objects.none()
    return User.objects.for_tenant(tenant)


def _session_qs(scope):
    from apps.accounts.models import Session
    tenant = tenant_or_none(scope)
    if tenant is None:
        return Session.objects.none()
    return Session.objects.for_tenant(tenant).alive()


def _login_attempt_qs(scope):
    from apps.accounts.models import LoginAttempt
    tenant = tenant_or_none(scope)
    if tenant is None:
        return LoginAttempt.objects.none()
    user_ids = _user_qs(scope).values_list("id", flat=True)
    return LoginAttempt.objects.filter(user_id__in=user_ids).alive()


def _mfa_device_qs(scope):
    from apps.accounts.models import MFADevice
    tenant = tenant_or_none(scope)
    if tenant is None:
        return MFADevice.objects.none()
    return MFADevice.objects.for_tenant(tenant).alive()


def _api_key_qs(scope):
    from apps.accounts.models import APIKey
    tenant = tenant_or_none(scope)
    if tenant is None:
        return APIKey.objects.none()
    return APIKey.objects.for_tenant(tenant).alive()


def _role_qs(scope):
    from apps.accounts.models import Role
    tenant = tenant_or_none(scope)
    if tenant is None:
        return Role.objects.none()
    return Role.objects.for_tenant(tenant).alive()


def _permission_qs(scope):
    from apps.accounts.models import Permission
    tenant = tenant_or_none(scope)
    if tenant is None:
        return Permission.objects.none()
    return Permission.objects.filter(Q(tenant=tenant) | Q(tenant__isnull=True, is_system=True)).alive()


def _audit_qs(scope):
    from apps.common.models import AuditEvent
    tenant = tenant_or_none(scope)
    if tenant is None:
        return AuditEvent.objects.none()
    return AuditEvent.objects.filter(tenant=tenant)


def _password_reset_qs(scope):
    from apps.accounts.models import PasswordReset
    tenant = tenant_or_none(scope)
    if tenant is None:
        return PasswordReset.objects.none()
    return PasswordReset.objects.filter(user__in=_user_qs(scope).values_list("id", flat=True)).alive()


def _password_history_qs(scope):
    from apps.accounts.models import PasswordHistory
    tenant = tenant_or_none(scope)
    if tenant is None:
        return PasswordHistory.objects.none()
    return PasswordHistory.objects.filter(user__in=_user_qs(scope).values_list("id", flat=True)).alive()


def _email_verification_qs(scope):
    from apps.accounts.models import EmailVerification
    tenant = tenant_or_none(scope)
    if tenant is None:
        return EmailVerification.objects.none()
    return EmailVerification.objects.filter(user__in=_user_qs(scope).values_list("id", flat=True)).alive()


def get_users(scope, *, status=None, user_type=None, is_mfa_enabled=None, is_email_verified=None):
    qs = _user_qs(scope)
    if status: qs = qs.filter(status=status)
    if user_type: qs = qs.filter(user_type=user_type)
    if is_mfa_enabled is not None: qs = qs.filter(is_mfa_enabled=is_mfa_enabled)
    if is_email_verified is not None: qs = qs.filter(is_email_verified=is_email_verified)
    return qs.order_by("created_at", "id")


def get_users_by_status(scope):
    return list(_user_qs(scope).values("status").annotate(count=Count("id")).order_by("status"))


def get_users_by_type(scope):
    return list(_user_qs(scope).values("user_type").annotate(count=Count("id")).order_by("user_type"))


def get_unverified_users(scope):
    return _user_qs(scope).filter(is_email_verified=False).order_by("-created_at")


def get_locked_users(scope):
    return _user_qs(scope).filter(status="locked").order_by("-locked_until")


def get_inactive_users(scope):
    return _user_qs(scope).filter(is_active=False).order_by("-updated_at")


def get_never_logged_in_users(scope):
    from django.utils import timezone as tz
    cutoff = tz.now() - tz.timedelta(days=1)
    return _user_qs(scope).filter(last_login_at__isnull=True, created_at__lt=cutoff).order_by("-created_at")


def get_recent_registrations(scope, *, days=30):
    start, end = date_bounds(scope, days=days)
    return _user_qs(scope).filter(created_at__gte=start, created_at__lte=end).order_by("-created_at")


def get_users_summary(scope):
    start, end = date_bounds(scope, days=30)
    qs = _user_qs(scope)
    agg = qs.aggregate(
        total=Count("id"),
        active=Count("id", filter=Q(status="active")),
        pending=Count("id", filter=Q(status="pending")),
        inactive=Count("id", filter=Q(status="inactive")),
        suspended=Count("id", filter=Q(status="suspended")),
        locked=Count("id", filter=Q(status="locked")),
        archived=Count("id", filter=Q(status="archived")),
        unverified=Count("id", filter=Q(is_email_verified=False)),
        mfa_enabled=Count("id", filter=Q(is_mfa_enabled=True)),
        recent_joins=Count("id", filter=Q(created_at__gte=start, created_at__lte=end)),
    )
    return {k: (v or 0) for k, v in agg.items()}


def get_sessions(scope, *, user_id=None, status=None, since=None):
    qs = _session_qs(scope)
    if user_id: qs = qs.filter(user_id=user_id)
    if status: qs = qs.filter(status=status)
    if since: qs = qs.filter(issued_at__gte=since)
    return qs.order_by("-issued_at", "id")


def get_sessions_by_user(scope, *, user_id):
    return get_sessions(scope, user_id=user_id).order_by("-issued_at", "id")


def get_active_sessions_count(scope):
    return _session_qs(scope).active().count()


def get_sessions_summary(scope):
    start, end = date_bounds(scope, days=30)
    qs = _session_qs(scope)
    agg = qs.aggregate(
        total=Count("id"),
        active=Count("id", filter=Q(status="active")),
        revoked_last_period=Count("id", filter=Q(status="revoked", revoked_at__gte=start, revoked_at__lte=end)),
        expired=Count("id", filter=Q(status="expired")),
        logged_out=Count("id", filter=Q(status="logged_out")),
        issued_last_period=Count("id", filter=Q(issued_at__gte=start, issued_at__lte=end)),
    )
    return {k: (v or 0) for k, v in agg.items()}


def get_login_frequency(scope, *, days=30, bucket="day"):
    from django.db.models.functions import TruncDay, TruncHour
    start, end = date_bounds(scope, days=days)
    trunc = TruncHour if bucket == "hour" else TruncDay
    qs = _session_qs(scope).filter(issued_at__gte=start, issued_at__lte=end)
    return list(qs.annotate(bucket=trunc("issued_at")).values("bucket").annotate(count=Count("id")).order_by("bucket"))


def get_login_attempts(scope, *, result=None, email=None, since=None):
    qs = _login_attempt_qs(scope)
    if result: qs = qs.filter(result=result)
    if email: qs = qs.filter(email__iexact=email)
    if since: qs = qs.filter(created_at__gte=since)
    return qs.order_by("-created_at", "id")


def get_login_failures_by_day(scope, *, days=30):
    from django.db.models.functions import TruncDay
    start, end = date_bounds(scope, days=days)
    qs = _login_attempt_qs(scope).failed().filter(created_at__gte=start, created_at__lte=end)
    return list(qs.annotate(bucket=TruncDay("created_at")).values("bucket").annotate(count=Count("id")).order_by("bucket"))


def get_top_failing_ips(scope, *, limit=10, days=30):
    start, end = date_bounds(scope, days=days)
    qs = _login_attempt_qs(scope).failed().filter(created_at__gte=start, created_at__lte=end, ip_address__isnull=False)
    return list(qs.values("ip_address").annotate(count=Count("id")).order_by("-count")[:limit])


def get_login_failures_by_reason(scope, *, days=30):
    start, end = date_bounds(scope, days=days)
    qs = _login_attempt_qs(scope).failed().filter(created_at__gte=start, created_at__lte=end)
    return list(qs.values("failure_reason").annotate(count=Count("id")).order_by("-count"))


def get_login_attempts_summary(scope, *, days=30):
    start, end = date_bounds(scope, days=days)
    qs = _login_attempt_qs(scope).filter(created_at__gte=start, created_at__lte=end)
    agg = qs.aggregate(
        total=Count("id"),
        success=Count("id", filter=Q(result="success")),
        failure=Count("id", filter=~Q(result="success")),
        locked=Count("id", filter=Q(result="locked")),
        throttled=Count("id", filter=Q(result="throttled")),
        invalid_mfa=Count("id", filter=Q(result="invalid_mfa")),
        invalid_credentials=Count("id", filter=Q(result="invalid_credentials")),
    )
    total = agg["total"] or 0
    success = agg["success"] or 0
    return {
        "total": total,
        "success": success,
        "failure": agg["failure"] or 0,
        "success_rate": round((success / total) * 100, 2) if total else 0.0,
        "locked": agg["locked"] or 0,
        "throttled": agg["throttled"] or 0,
        "invalid_mfa": agg["invalid_mfa"] or 0,
        "invalid_credentials": agg["invalid_credentials"] or 0,
    }


def get_mfa_devices(scope, *, user_id=None, mfa_type=None, is_active=None):
    qs = _mfa_device_qs(scope)
    if user_id: qs = qs.filter(user_id=user_id)
    if mfa_type: qs = qs.filter(mfa_type=mfa_type)
    if is_active is not None: qs = qs.filter(is_active=is_active)
    return qs.order_by("-created_at", "id")


def get_mfa_adoption_rate(scope):
    qs = _user_qs(scope)
    agg = qs.aggregate(total=Count("id"), enabled=Count("id", filter=Q(is_mfa_enabled=True)))
    total = agg["total"] or 0
    enabled = agg["enabled"] or 0
    return {
        "total_users": total,
        "mfa_enabled_users": enabled,
        "adoption_rate_pct": round((enabled / total) * 100, 2) if total else 0.0,
    }


def get_mfa_devices_by_type(scope):
    return list(_mfa_device_qs(scope).filter(is_active=True).values("mfa_type").annotate(count=Count("id")).order_by("mfa_type"))


def get_stale_mfa_devices(scope, *, days=180):
    from datetime import timedelta
    cutoff = timezone.now() - timedelta(days=days)
    return _mfa_device_qs(scope).filter(is_active=True, last_used_at__lt=cutoff).order_by("last_used_at")


def get_backup_codes_remaining(scope, *, user_id=None):
    qs = _mfa_device_qs(scope).filter(mfa_type="backup_codes", is_active=True).only("id", "user_id", "backup_codes")
    if user_id: qs = qs.filter(user_id=user_id)
    return [{"user_id": str(d.user_id), "device_id": str(d.id), "remaining": len(d.backup_codes or [])} for d in qs]


def get_mfa_summary(scope, *, days=180):
    from datetime import timedelta
    adoption = get_mfa_adoption_rate(scope)
    cutoff = timezone.now() - timedelta(days=days)
    devices = _mfa_device_qs(scope).filter(is_active=True)
    agg = devices.aggregate(active=Count("id"), stale=Count("id", filter=Q(last_used_at__lt=cutoff)))
    return {
        **adoption,
        "active_devices": agg["active"] or 0,
        "stale_devices": agg["stale"] or 0,
        "by_type": get_mfa_devices_by_type(scope),
    }


def get_api_keys(scope, *, user_id=None, status=None):
    qs = _api_key_qs(scope)
    if user_id: qs = qs.filter(user_id=user_id)
    if status: qs = qs.filter(status=status)
    return qs.order_by("-created_at", "id")


def get_api_keys_by_status(scope):
    return list(_api_key_qs(scope).values("status").annotate(count=Count("id")).order_by("status"))


def get_expiring_api_keys(scope, *, days=30):
    from datetime import timedelta
    now = timezone.now()
    cutoff = now + timedelta(days=days)
    return _api_key_qs(scope).filter(status="active", expires_at__isnull=False, expires_at__gte=now, expires_at__lte=cutoff).order_by("expires_at")


def get_unused_api_keys(scope, *, days=90):
    from datetime import timedelta
    cutoff = timezone.now() - timedelta(days=days)
    return _api_key_qs(scope).filter(status="active", last_used_at__lt=cutoff).order_by("last_used_at")


def get_api_keys_by_user(scope, *, user_id):
    return get_api_keys(scope, user_id=user_id).order_by("-created_at", "id")


def get_api_keys_summary(scope):
    from datetime import timedelta
    start, end = date_bounds(scope, days=30)
    qs = _api_key_qs(scope)
    now = timezone.now()
    cutoff = now + timedelta(days=30)
    agg = qs.aggregate(
        total=Count("id"),
        active=Count("id", filter=Q(status="active")),
        revoked=Count("id", filter=Q(status="revoked")),
        expired=Count("id", filter=Q(status="expired")),
        expiring_soon=Count("id", filter=Q(status="active", expires_at__isnull=False, expires_at__gte=now, expires_at__lte=cutoff)),
        used_last_period=Count("id", filter=Q(last_used_at__gte=start, last_used_at__lte=end)),
    )
    return {k: (v or 0) for k, v in agg.items()}


def get_roles(scope, *, is_system=None, is_active=None):
    qs = _role_qs(scope)
    if is_system is not None: qs = qs.filter(is_system=is_system)
    if is_active is not None: qs = qs.filter(is_active=is_active)
    return qs.order_by("name", "id")


def get_role_permissions_map(scope):
    qs = _role_qs(scope).prefetch_related("permissions")
    return [
        {
            "role_id": str(role.id),
            "role_code": role.code,
            "role_name": role.name,
            "is_system": role.is_system,
            "permission_codes": [p.code for p in role.permissions.all()],
        }
        for role in qs
    ]


def get_role_usage(scope):
    from apps.tenants.models import TenantMembership
    tenant = tenant_or_none(scope)
    if tenant is None:
        return []
    role_codes = list(_role_qs(scope).values_list("code", flat=True))
    counts = TenantMembership.objects.filter(tenant=tenant, role__in=role_codes, is_active=True).values("role").annotate(count=Count("id"))
    counts_map = {row["role"]: row["count"] for row in counts}
    return [{"role_code": code, "count": counts_map.get(code, 0)} for code in role_codes]


def get_roles_summary(scope):
    qs = _role_qs(scope)
    agg = qs.aggregate(
        total=Count("id"),
        system=Count("id", filter=Q(is_system=True)),
        custom=Count("id", filter=Q(is_system=False)),
        default=Count("id", filter=Q(is_default=True)),
        active=Count("id", filter=Q(is_active=True)),
    )
    return {k: (v or 0) for k, v in agg.items()}


def get_permissions(scope, *, resource=None, action=None):
    qs = _permission_qs(scope)
    if resource: qs = qs.filter(resource=resource)
    if action: qs = qs.filter(action=action)
    return qs.order_by("resource", "action", "id")


def get_permissions_by_resource(scope):
    return list(_permission_qs(scope).values("resource").annotate(count=Count("id")).order_by("resource"))


def get_orphaned_permissions(scope):
    return _permission_qs(scope).filter(is_system=False, roles__isnull=True).order_by("code")


def get_audit_events(scope, *, action=None, actor_id=None, target_type=None, since=None):
    qs = _audit_qs(scope)
    if action: qs = qs.filter(action=action)
    if actor_id: qs = qs.filter(actor_id=actor_id)
    if target_type: qs = qs.filter(target_type=target_type)
    if since: qs = qs.filter(created_at__gte=since)
    return qs.order_by("-created_at", "-id")


def get_audit_events_for_user(scope, *, user_id, since=None):
    return get_audit_events(scope, actor_id=user_id, since=since)


def get_audit_events_for_target(scope, *, target_type, target_id):
    return _audit_qs(scope).filter(target_type=target_type, target_id=str(target_id)).order_by("-created_at", "-id")


def get_security_audit_events(scope, *, days=30):
    start, end = date_bounds(scope, days=days)
    security_actions = [
        "login_success", "login_failed", "login_blocked", "login_locked", "login_mfa_required",
        "logout", "logout_all", "mfa_enrolled", "mfa_enabled", "mfa_disabled", "mfa_verified",
        "mfa_failed", "mfa_backup_codes_regenerated", "mfa_device_removed", "password_changed",
        "password_reset_requested", "password_reset_confirmed", "session_created", "session_revoked",
        "session_expired", "session_idle_expired", "api_key_created", "api_key_revoked",
        "api_key_expired", "user_locked", "user_unlocked",
    ]
    return _audit_qs(scope).filter(action__in=security_actions, created_at__gte=start, created_at__lte=end).order_by("-created_at", "-id")


def get_activity_feed(scope, *, days=30, limit=50):
    start, end = date_bounds(scope, days=days)
    return list(_audit_qs(scope).filter(created_at__gte=start, created_at__lte=end).order_by("-created_at", "-id")[:limit])


def get_audit_summary(scope, *, days=30):
    start, end = date_bounds(scope, days=days)
    qs = _audit_qs(scope).filter(created_at__gte=start, created_at__lte=end)
    return {
        "total": qs.count(),
        "security_total": get_security_audit_events(scope, days=days).count(),
        "top_actions": list(qs.values("action").annotate(count=Count("id")).order_by("-count")[:20]),
        "top_actors": list(qs.filter(actor__isnull=False).values("actor_id", "actor__email").annotate(count=Count("id")).order_by("-count")[:10]),
    }


def get_password_reset_requests(scope, *, since=None):
    qs = _password_reset_qs(scope)
    if since: qs = qs.filter(created_at__gte=since)
    return qs.order_by("-created_at", "id")


def get_password_reset_completion_rate(scope, *, days=30):
    start, end = date_bounds(scope, days=days)
    qs = _password_reset_qs(scope).filter(created_at__gte=start, created_at__lte=end)
    agg = qs.aggregate(issued=Count("id"), used=Count("id", filter=Q(status="used")), expired=Count("id", filter=Q(status="expired")))
    issued = agg["issued"] or 0
    used = agg["used"] or 0
    return {
        "issued": issued,
        "used": used,
        "expired": agg["expired"] or 0,
        "completion_rate_pct": round((used / issued) * 100, 2) if issued else 0.0,
    }


def get_password_history_events(scope, *, since=None):
    qs = _password_history_qs(scope)
    if since: qs = qs.filter(created_at__gte=since)
    return qs.order_by("-created_at", "id")


def get_email_verifications(scope, *, status=None, since=None):
    qs = _email_verification_qs(scope)
    if status: qs = qs.filter(status=status)
    if since: qs = qs.filter(created_at__gte=since)
    return qs.order_by("-created_at", "id")


def get_email_verifications_by_status(scope):
    return list(_email_verification_qs(scope).values("status").annotate(count=Count("id")).order_by("status"))


def get_pending_email_verifications(scope):
    return _email_verification_qs(scope).filter(status="pending").order_by("expires_at")


def get_email_verification_summary(scope, *, days=30):
    start, end = date_bounds(scope, days=days)
    qs = _email_verification_qs(scope).filter(created_at__gte=start, created_at__lte=end)
    agg = qs.aggregate(
        issued=Count("id"),
        verified=Count("id", filter=Q(status="verified")),
        pending=Count("id", filter=Q(status="pending")),
        expired=Count("id", filter=Q(status="expired")),
        revoked=Count("id", filter=Q(status="revoked")),
    )
    issued = agg["issued"] or 0
    verified = agg["verified"] or 0
    return {
        "issued": issued,
        "verified": verified,
        "pending": agg["pending"] or 0,
        "expired": agg["expired"] or 0,
        "revoked": agg["revoked"] or 0,
        "verification_rate_pct": round((verified / issued) * 100, 2) if issued else 0.0,
    }