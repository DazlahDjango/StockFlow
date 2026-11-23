from rest_framework.throttling import AnonRateThrottle, ScopedRateThrottle, UserRateThrottle


class BaseAuthThrottle(AnonRateThrottle):
    scope = "auth"


class LoginThrottle(AnonRateThrottle):
    scope = "auth_login"

    def get_cache_key(self, request, view):
        email = ""
        try:
            email = (request.data or {}).get("email", "") if hasattr(request, "data") else ""
        except Exception:
            email = ""
        if email:
            return f"throttle:auth_login:{self.get_ident(request)}:{email.lower()}"
        return super().get_cache_key(request, view)


class LoginIpThrottle(AnonRateThrottle):
    scope = "auth_login_ip"


class MFAVerifyThrottle(AnonRateThrottle):
    scope = "auth_mfa_verify"

    def get_cache_key(self, request, view):
        mfa_token = ""
        try:
            mfa_token = (request.data or {}).get("mfa_token", "") if hasattr(request, "data") else ""
        except Exception:
            mfa_token = ""
        if mfa_token:
            return f"throttle:auth_mfa:{self.get_ident(request)}:{mfa_token[-12:]}"
        return super().get_cache_key(request, view)


class PasswordResetRequestThrottle(AnonRateThrottle):
    scope = "auth_password_reset_request"


class PasswordResetConfirmThrottle(AnonRateThrottle):
    scope = "auth_password_reset_confirm"


class EmailVerificationResendThrottle(AnonRateThrottle):
    scope = "auth_email_verification_resend"


class RegistrationThrottle(AnonRateThrottle):
    scope = "auth_registration"


class InvitationAcceptThrottle(AnonRateThrottle):
    scope = "auth_invitation_accept"


class PasswordChangeThrottle(UserRateThrottle):
    scope = "auth_password_change"


class MFAManagementThrottle(UserRateThrottle):
    scope = "auth_mfa_management"


class APIKeyManagementThrottle(UserRateThrottle):
    scope = "auth_api_key_management"


class SessionManagementThrottle(UserRateThrottle):
    scope = "auth_session_management"


class ProfileUpdateThrottle(UserRateThrottle):
    scope = "auth_profile_update"


class AvatarUploadThrottle(UserRateThrottle):
    scope = "auth_avatar_upload"


class ScopedEndpointThrottle(ScopedRateThrottle):
    pass