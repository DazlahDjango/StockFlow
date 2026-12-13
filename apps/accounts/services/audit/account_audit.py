from apps.common.constants import AuditAction
from apps.common.services.audit import record_audit, record_security_event


class AccountAuditService:
    TARGET_USER = "accounts.user"
    TARGET_USER_PROFILE = "accounts.userprofile"
    TARGET_USER_PREFERENCES = "accounts.userpreferences"
    TARGET_SESSION = "accounts.session"
    TARGET_MFA_DEVICE = "accounts.mfadevice"
    TARGET_API_KEY = "accounts.apikey"
    TARGET_INVITATION = "tenants.tenantinvitation"
    TARGET_LOGIN_ATTEMPT = "accounts.loginattempt"
    TARGET_PASSWORD_RESET = "accounts.passwordreset"
    TARGET_EMAIL_VERIFICATION = "accounts.emailverification"
    TARGET_PASSWORD_HISTORY = "accounts.passwordhistory"

    @staticmethod
    def snapshot_user(user):
        if user is None:
            return None
        return {
            "id": str(user.id),
            "email": user.email,
            "username": user.username,
            "status": user.status,
            "user_type": user.user_type,
            "is_active": user.is_active,
            "is_email_verified": user.is_email_verified,
            "is_mfa_enabled": user.is_mfa_enabled,
        }

    @staticmethod
    def snapshot_session(session):
        if session is None:
            return None
        return {
            "id": str(session.id),
            "user_id": str(session.user_id),
            "tenant_id": str(session.tenant_id),
            "status": session.status,
            "revoke_reason": session.revoke_reason,
            "device_id": session.device_id,
            "ip_address": session.ip_address,
        }

    @staticmethod
    def snapshot_mfa_device(device):
        if device is None:
            return None
        return {
            "id": str(device.id),
            "user_id": str(device.user_id),
            "tenant_id": str(device.tenant_id),
            "mfa_type": device.mfa_type,
            "is_primary": device.is_primary,
            "is_active": device.is_active,
            "confirmed": device.is_confirmed,
        }

    @staticmethod
    def snapshot_api_key(key):
        if key is None:
            return None
        return {
            "id": str(key.id),
            "user_id": str(key.user_id),
            "tenant_id": str(key.tenant_id),
            "prefix": key.prefix,
            "name": key.name,
            "status": key.status,
            "scopes": list(key.scopes or []),
        }

    @staticmethod
    def snapshot_invitation(invitation):
        if invitation is None:
            return None
        from apps.accounts.services.registration.invitation import InvitationService
        return {
            "id": str(getattr(invitation, "id", "")),
            "tenant_id": str(getattr(invitation, "tenant_id", "")),
            "email": getattr(invitation, "email", ""),
            "status": getattr(invitation, "status", ""),
            "role_id": str(InvitationService.role_id_for(invitation) or ""),
        }

    @staticmethod
    def snapshot_profile(profile):
        if profile is None:
            return None
        return {
            "user_id": str(profile.user_id),
            "display_name": profile.display_name,
            "job_title": profile.job_title,
            "department": profile.department,
            "country": profile.country,
        }

    @staticmethod
    def snapshot_preferences(prefs):
        if prefs is None:
            return None
        return {
            "user_id": str(prefs.user_id),
            "language": prefs.language,
            "timezone": prefs.timezone,
            "theme": prefs.theme,
            "enabled_channels": list(prefs.enabled_channels or []),
            "enabled_categories": list(prefs.enabled_categories or []),
            "security_alerts": prefs.security_alerts,
            "marketing_opt_in": prefs.marketing_opt_in,
        }

    @staticmethod
    def emit(*, action, tenant=None, actor=None, target_type="", target_id="", before=None, after=None, metadata=None, request=None, require_target=None):
        from apps.common.services.audit import record_audit
        return record_audit(
            action=action,
            actor=actor,
            tenant=tenant,
            tenant_required=False,
            require_target=require_target if require_target is not None else bool(target_type and target_id),
            target_type=target_type or "",
            target_id=str(target_id) if target_id else "",
            before=before,
            after=after,
            metadata=metadata,
            request=request,
        )

    @staticmethod
    def login_succeeded(*, actor, tenant, session, request=None):
        return record_audit(action=AuditAction.LOGIN_SUCCESS, actor=actor, tenant=tenant, tenant_required=tenant is not None, target_type=AccountAuditService.TARGET_SESSION, target_id=str(session.id), after=AccountAuditService.snapshot_session(session), request=request)

    @staticmethod
    def login_failed(*, email, reason, tenant=None, request=None):
        return record_security_event(action=AuditAction.LOGIN_FAILED, actor=None, tenant=tenant, metadata={"email": email, "reason": reason}, request=request)

    @staticmethod
    def login_blocked(*, email, reason, tenant=None, request=None):
        return record_security_event(action=AuditAction.LOGIN_BLOCKED, actor=None, tenant=tenant, metadata={"email": email, "reason": reason}, request=request)

    @staticmethod
    def login_locked(*, actor, reason, tenant=None, request=None):
        return record_security_event(action=AuditAction.LOGIN_LOCKED, actor=actor, tenant=tenant, metadata={"reason": reason}, request=request)

    @staticmethod
    def logout(*, actor, tenant, session, request=None):
        return record_audit(action=AuditAction.LOGOUT, actor=actor, tenant=tenant, tenant_required=tenant is not None, target_type=AccountAuditService.TARGET_SESSION, target_id=str(session.id), after=AccountAuditService.snapshot_session(session), request=request)

    @staticmethod
    def logout_all(*, actor, tenant, revoked_count, request=None):
        return record_audit(action=AuditAction.LOGOUT_ALL, actor=actor, tenant=tenant, tenant_required=tenant is not None, target_type=AccountAuditService.TARGET_USER, target_id=str(actor.id), metadata={"revoked_count": revoked_count}, request=request)

    @staticmethod
    def password_changed(*, actor, user, request=None):
        return record_audit(action=AuditAction.PASSWORD_CHANGED, actor=actor, tenant=None, tenant_required=False, target_type=AccountAuditService.TARGET_USER, target_id=str(user.id), metadata={"by_self": str(actor.id) == str(user.id)}, request=request)

    @staticmethod
    def password_reset_requested(*, email, request=None):
        return record_security_event(action=AuditAction.PASSWORD_RESET_REQUESTED, actor=None, tenant=None, metadata={"email": email}, request=request)

    @staticmethod
    def password_reset_confirmed(*, actor, user, request=None):
        return record_audit(action=AuditAction.PASSWORD_RESET_CONFIRMED, actor=actor, tenant=None, tenant_required=False, target_type=AccountAuditService.TARGET_USER, target_id=str(user.id), request=request)

    @staticmethod
    def mfa_enabled(*, actor, tenant, device, request=None):
        return record_audit(action=AuditAction.MFA_ENABLED, actor=actor, tenant=tenant, tenant_required=True, target_type=AccountAuditService.TARGET_MFA_DEVICE, target_id=str(device.id), after=AccountAuditService.snapshot_mfa_device(device), request=request)

    @staticmethod
    def mfa_disabled(*, actor, tenant, request=None):
        return record_audit(action=AuditAction.MFA_DISABLED, actor=actor, tenant=tenant, tenant_required=True, target_type=AccountAuditService.TARGET_USER, target_id=str(actor.id), request=request)

    @staticmethod
    def mfa_verified(*, actor, tenant, request=None):
        return record_security_event(action=AuditAction.MFA_VERIFIED, actor=actor, tenant=tenant, request=request)

    @staticmethod
    def mfa_failed(*, actor, tenant, request=None):
        return record_security_event(action=AuditAction.MFA_FAILED, actor=actor, tenant=tenant, request=request)

    @staticmethod
    def session_revoked(*, actor, tenant, session, request=None):
        return record_audit(action=AuditAction.SESSION_REVOKED, actor=actor, tenant=tenant, tenant_required=True, target_type=AccountAuditService.TARGET_SESSION, target_id=str(session.id), after=AccountAuditService.snapshot_session(session), request=request)

    @staticmethod
    def api_key_created(*, actor, tenant, api_key, request=None):
        return record_audit(action=AuditAction.API_KEY_CREATED, actor=actor, tenant=tenant, tenant_required=True, target_type=AccountAuditService.TARGET_API_KEY, target_id=str(api_key.id), after=AccountAuditService.snapshot_api_key(api_key), request=request)

    @staticmethod
    def api_key_revoked(*, actor, tenant, api_key, request=None):
        return record_audit(action=AuditAction.API_KEY_REVOKED, actor=actor, tenant=tenant, tenant_required=True, target_type=AccountAuditService.TARGET_API_KEY, target_id=str(api_key.id), before=AccountAuditService.snapshot_api_key(api_key), request=request)

    @staticmethod
    def invitation_sent(*, actor, tenant, invitation, request=None):
        return record_audit(action=AuditAction.INVITATION_SENT, actor=actor, tenant=tenant, tenant_required=True, target_type=AccountAuditService.TARGET_INVITATION, target_id=str(invitation.id), after=AccountAuditService.snapshot_invitation(invitation), request=request)

    @staticmethod
    def invitation_accepted(*, actor, tenant, invitation, request=None):
        return record_audit(action=AuditAction.INVITATION_ACCEPTED, actor=actor, tenant=tenant, tenant_required=True, target_type=AccountAuditService.TARGET_INVITATION, target_id=str(invitation.id), after=AccountAuditService.snapshot_invitation(invitation), request=request)

    @staticmethod
    def invitation_revoked(*, actor, tenant, invitation, request=None):
        return record_audit(action=AuditAction.INVITATION_REVOKED, actor=actor, tenant=tenant, tenant_required=True, target_type=AccountAuditService.TARGET_INVITATION, target_id=str(invitation.id), before=AccountAuditService.snapshot_invitation(invitation), request=request)

    @staticmethod
    def user_registered(*, user, request=None):
        return record_security_event(action=AuditAction.USER_REGISTERED, actor=user, tenant=None, target=user, metadata={"email": user.email}, request=request)

    @staticmethod
    def email_verified(*, actor, request=None):
        return record_security_event(action=AuditAction.EMAIL_VERIFIED, actor=actor, tenant=None, target=actor, request=request)

    @staticmethod
    def email_verification_sent(*, actor, user, request=None):
        return record_security_event(action=AuditAction.EMAIL_VERIFICATION_SENT, actor=actor, tenant=None, target=user, request=request)

    @staticmethod
    def profile_updated(*, actor, user, before, after, request=None):
        return record_audit(action=AuditAction.PROFILE_UPDATED, actor=actor, tenant=None, tenant_required=False, target_type=AccountAuditService.TARGET_USER_PROFILE, target_id=str(user.id), before=before, after=after, request=request)

    @staticmethod
    def preferences_updated(*, actor, user, before, after, request=None):
        return record_audit(action=AuditAction.PREFERENCES_UPDATED, actor=actor, tenant=None, tenant_required=False, target_type=AccountAuditService.TARGET_USER_PREFERENCES, target_id=str(user.id), before=before, after=after, request=request)

    @staticmethod
    def avatar_updated(*, actor, user, request=None):
        return record_audit(action=AuditAction.AVATAR_UPDATED, actor=actor, tenant=None, tenant_required=False, target_type=AccountAuditService.TARGET_USER_PROFILE, target_id=str(user.id), request=request)

    @staticmethod
    def avatar_removed(*, actor, user, request=None):
        return record_audit(action=AuditAction.AVATAR_REMOVED, actor=actor, tenant=None, tenant_required=False, target_type=AccountAuditService.TARGET_USER_PROFILE, target_id=str(user.id), request=request)