from rest_framework import status


class AccountError(Exception):
    code = "account_error"
    message = "An account error occurred."
    status_code = status.HTTP_400_BAD_REQUEST

    def __init__(self, message=None, code=None, details=None, status_code=None):
        self.message = message or self.message
        self.code = code or self.code
        self.details = details or {}
        if status_code is not None:
            self.status_code = status_code
        super().__init__(self.message)

    def to_dict(self):
        payload = {"code": self.code, "message": self.message}
        if self.details:
            payload["details"] = self.details
        return payload


class ValidationError(AccountError):
    code = "validation_error"
    message = "Validation failed."
    status_code = status.HTTP_400_BAD_REQUEST


class AuthenticationError(AccountError):
    code = "authentication_error"
    message = "Authentication failed."
    status_code = status.HTTP_401_UNAUTHORIZED


class PermissionDeniedError(AccountError):
    code = "permission_denied"
    message = "You do not have permission to perform this action."
    status_code = status.HTTP_403_FORBIDDEN


class NotFoundError(AccountError):
    code = "not_found"
    message = "Resource not found."
    status_code = status.HTTP_404_NOT_FOUND


class ConflictError(AccountError):
    code = "conflict"
    message = "Resource conflict."
    status_code = status.HTTP_409_CONFLICT


class ThrottledError(AccountError):
    code = "throttled"
    message = "Too many requests."
    status_code = status.HTTP_429_TOO_MANY_REQUESTS


class InvalidCredentialsError(AuthenticationError):
    code = "invalid_credentials"
    message = "Invalid email or password."


class InvalidTokenError(AuthenticationError):
    code = "invalid_token"
    message = "Invalid or expired token."


class TokenExpiredError(InvalidTokenError):
    code = "token_expired"
    message = "Token has expired."


class TokenRevokedError(InvalidTokenError):
    code = "token_revoked"
    message = "Token has been revoked."


class AccountInactiveError(AuthenticationError):
    code = "account_inactive"
    message = "Account is not active."


class AccountSuspendedError(AuthenticationError):
    code = "account_suspended"
    message = "Account is suspended."


class AccountArchivedError(AuthenticationError):
    code = "account_archived"
    message = "Account is archived."


class AccountLockedError(AuthenticationError):
    code = "account_locked"
    message = "Account is temporarily locked due to failed login attempts."


class AccountUnverifiedError(AuthenticationError):
    code = "account_unverified"
    message = "Account email has not been verified."


class MFARequiredError(AuthenticationError):
    code = "mfa_required"
    message = "Multi-factor authentication is required."


class MFAInvalidError(AuthenticationError):
    code = "mfa_invalid"
    message = "Invalid MFA code."


class MFADeviceNotFoundError(NotFoundError):
    code = "mfa_device_not_found"
    message = "MFA device not found."


class MFAAlreadyEnabledError(ConflictError):
    code = "mfa_already_enabled"
    message = "MFA is already enabled."


class MFANotEnabledError(AccountError):
    code = "mfa_not_enabled"
    message = "MFA is not enabled."
    status_code = status.HTTP_400_BAD_REQUEST


class EmailAlreadyExistsError(ConflictError):
    code = "email_already_exists"
    message = "An account with this email already exists."


class UsernameAlreadyExistsError(ConflictError):
    code = "username_already_exists"
    message = "This username is already taken."


class EmailNotVerifiedError(AccountError):
    code = "email_not_verified"
    message = "Email address has not been verified."
    status_code = status.HTTP_400_BAD_REQUEST


class InvalidEmailVerificationTokenError(AccountError):
    code = "invalid_email_verification_token"
    message = "Invalid or expired email verification token."
    status_code = status.HTTP_400_BAD_REQUEST


class EmailVerificationExpiredError(InvalidEmailVerificationTokenError):
    code = "email_verification_expired"
    message = "Email verification token has expired."


class EmailVerificationResendTooSoonError(ThrottledError):
    code = "email_verification_resend_too_soon"
    message = "Please wait before requesting another verification email."


class InvalidPasswordResetTokenError(AccountError):
    code = "invalid_password_reset_token"
    message = "Invalid or expired password reset token."
    status_code = status.HTTP_400_BAD_REQUEST


class PasswordResetExpiredError(InvalidPasswordResetTokenError):
    code = "password_reset_expired"
    message = "Password reset token has expired."


class PasswordResetAlreadyUsedError(InvalidPasswordResetTokenError):
    code = "password_reset_already_used"
    message = "Password reset token has already been used."


class PasswordTooWeakError(ValidationError):
    code = "password_too_weak"
    message = "Password does not meet security requirements."


class PasswordReusedError(ValidationError):
    code = "password_reused"
    message = "Password was recently used. Choose a new password."


class PasswordMismatchError(ValidationError):
    code = "password_mismatch"
    message = "Passwords do not match."


class CurrentPasswordIncorrectError(ValidationError):
    code = "current_password_incorrect"
    message = "Current password is incorrect."


class PasswordChangeNotAllowedError(PermissionDeniedError):
    code = "password_change_not_allowed"
    message = "Password change is not allowed for this account."


class InvitationNotFoundError(NotFoundError):
    code = "invitation_not_found"
    message = "Invitation not found."


class InvitationExpiredError(AccountError):
    code = "invitation_expired"
    message = "Invitation has expired."
    status_code = status.HTTP_400_BAD_REQUEST


class InvitationAlreadyAcceptedError(ConflictError):
    code = "invitation_already_accepted"
    message = "Invitation has already been accepted."


class InvitationAlreadyRevokedError(ConflictError):
    code = "invitation_already_revoked"
    message = "Invitation has already been revoked."


class InvitationEmailMismatchError(ValidationError):
    code = "invitation_email_mismatch"
    message = "Invitation was issued to a different email address."


class SessionNotFoundError(NotFoundError):
    code = "session_not_found"
    message = "Session not found."


class SessionExpiredError(AuthenticationError):
    code = "session_expired"
    message = "Session has expired."


class SessionRevokedError(AuthenticationError):
    code = "session_revoked"
    message = "Session has been revoked."


class APIKeyNotFoundError(NotFoundError):
    code = "api_key_not_found"
    message = "API key not found."


class APIKeyInvalidError(AuthenticationError):
    code = "api_key_invalid"
    message = "Invalid API key."


class APIKeyExpiredError(AuthenticationError):
    code = "api_key_expired"
    message = "API key has expired."


class APIKeyRevokedError(AuthenticationError):
    code = "api_key_revoked"
    message = "API key has been revoked."


class APIKeyLimitExceededError(ConflictError):
    code = "api_key_limit_exceeded"
    message = "Maximum number of active API keys reached."


class TenantContextMissingError(AccountError):
    code = "tenant_context_missing"
    message = "Tenant context is required for this operation."
    status_code = status.HTTP_400_BAD_REQUEST


class TenantAccessDeniedError(PermissionDeniedError):
    code = "tenant_access_denied"
    message = "You do not have access to this tenant."


class RoleNotFoundError(NotFoundError):
    code = "role_not_found"
    message = "Role not found."


class PermissionNotFoundError(NotFoundError):
    code = "permission_not_found"
    message = "Permission not found."


class RateLimitedError(ThrottledError):
    code = "rate_limited"
    message = "Rate limit exceeded. Please try again later."


class InternalError(AccountError):
    code = "internal_error"
    message = "An internal error occurred."
    status_code = status.HTTP_500_INTERNAL_SERVER_ERROR