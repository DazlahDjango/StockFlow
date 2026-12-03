from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.accounts.api.views.api_key import APIKeyViewSet
from apps.accounts.api.views.auth import LockoutCheckView, LoginView, LogoutView, MFALoginVerifyView, PlatformLoginView, PlatformLogoutView, PlatformMFALoginVerifyView, PlatformRefreshView, RefreshTokenView
from apps.accounts.api.views.email_verification import EmailVerificationConfirmView, EmailVerificationResendView
from apps.accounts.api.views.invitation import InvitationAcceptView, InvitationRevokeView, InvitationSendView
from apps.accounts.api.views.mfa import MFADeviceViewSet, MFADisableView, MFAEnrollView, MFAConfirmView, MFARegenerateBackupCodesView
from apps.accounts.api.views.password import AdminPasswordResetView, PasswordChangeView, PasswordResetConfirmView, PasswordResetRequestView
from apps.accounts.api.views.permission import PermissionViewSet
from apps.accounts.api.views.preferences import ResetPreferencesView, UserPreferencesView
from apps.accounts.api.views.profile import AvatarView, UserProfileView
from apps.accounts.api.views.registration import ActivateUserView, DeactivateUserView, RegisterView, ResendVerificationView
from apps.accounts.api.views.role import RoleViewSet
from apps.accounts.api.views.session import RevokeAllSessionsView, SessionViewSet
from apps.accounts.api.views.user import MeView, UserViewSet


# ---------------------------------------------------------------------------
# PUBLIC routes — no tenant in the path
# These endpoints operate before tenant context exists (registration, login,
# password reset, email verification, invitation acceptance).
# ---------------------------------------------------------------------------

public_auth_urlpatterns = [
    path("login/", PlatformLoginView.as_view(), name="accounts-platform-login"),
    path("logout/", PlatformLogoutView.as_view(), name="accounts-platform-logout"),
    path("refresh/", PlatformRefreshView.as_view(), name="accounts-platform-refresh"),
    path("mfa/verify/", PlatformMFALoginVerifyView.as_view(), name="accounts-platform-mfa-verify"),
    path("register/", RegisterView.as_view(), name="accounts-public-register"),
    path("email/verify/confirm/", EmailVerificationConfirmView.as_view(), name="accounts-public-email-verification-confirm"),
    path("email/verify/resend/", EmailVerificationResendView.as_view(), name="accounts-public-email-verification-resend"),
    path("password/reset/", PasswordResetRequestView.as_view(), name="accounts-public-password-reset-request"),
    path("password/reset/confirm/", PasswordResetConfirmView.as_view(), name="accounts-public-password-reset-confirm"),
]


# ---------------------------------------------------------------------------
# TENANT-SCOPED routes — mounted under /api/t/<tenant_slug>/accounts/
# ---------------------------------------------------------------------------

router = DefaultRouter()

# Top-level collections
router.register(r"users", UserViewSet, basename="user")
router.register(r"roles", RoleViewSet, basename="role")
router.register(r"permissions", PermissionViewSet, basename="permission")
router.register(r"mfa/devices", MFADeviceViewSet, basename="mfa-device")
router.register(r"api-keys", APIKeyViewSet, basename="api-key")


# Nested collections — registered under a parent ID.
# DRF doesn't support nested routers in core; standard pattern is explicit paths
# that call the same ViewSet with the parent ID in kwargs.

nested_user_patterns = [
    # Sessions of a specific user
    path("<uuid:user_pk>/sessions/", SessionViewSet.as_view({"get": "list"}), name="user-sessions-list"),
    path("<uuid:user_pk>/sessions/<uuid:pk>/", SessionViewSet.as_view({"get": "retrieve", "delete": "destroy"}), name="user-sessions-detail"),
    # API keys of a specific user
    path("<uuid:user_pk>/api-keys/", APIKeyViewSet.as_view({"get": "list", "post": "create"}), name="user-api-keys-list"),
    path("<uuid:user_pk>/api-keys/<uuid:pk>/", APIKeyViewSet.as_view({"get": "retrieve", "delete": "destroy"}), name="user-api-keys-detail"),
    # MFA devices of a specific user
    path("<uuid:user_pk>/mfa/devices/", MFADeviceViewSet.as_view({"get": "list"}), name="user-mfa-devices-list"),
    path("<uuid:user_pk>/mfa/devices/<uuid:pk>/", MFADeviceViewSet.as_view({"get": "retrieve", "delete": "destroy"}), name="user-mfa-devices-detail"),
]




tenant_scoped_urlpatterns = [
    path("auth/login/", LoginView.as_view(), name="accounts-tenant-login"),
    path("auth/logout/", LogoutView.as_view(), name="accounts-tenant-logout"),
    path("auth/refresh/", RefreshTokenView.as_view(), name="accounts-tenant-refresh"),
    path("auth/mfa/verify/", MFALoginVerifyView.as_view(), name="accounts-tenant-mfa-login-verify"),
    path("auth/lockout/check/", LockoutCheckView.as_view(), name="accounts-tenant-lockout-check"),
    path("auth/mfa/enroll/", MFAEnrollView.as_view(), name="accounts-tenant-mfa-enroll"),
    path("auth/mfa/confirm/", MFAConfirmView.as_view(), name="accounts-tenant-mfa-confirm"),
    path("auth/mfa/disable/", MFADisableView.as_view(), name="accounts-tenant-mfa-disable"),
    path("auth/mfa/backup-codes/regenerate/", MFARegenerateBackupCodesView.as_view(), name="accounts-tenant-mfa-backup-codes-regenerate"),
    path("auth/password/change/", PasswordChangeView.as_view(), name="accounts-tenant-password-change"),
    path("invitations/accept/", InvitationAcceptView.as_view(), name="accounts-tenant-invitation-accept"),
    path("invitations/send/", InvitationSendView.as_view(), name="accounts-tenant-invitation-send"),
    path("invitations/<uuid:invitation_id>/revoke/", InvitationRevokeView.as_view(), name="accounts-tenant-invitation-revoke"),
    path("users/<uuid:user_id>/password/reset/", AdminPasswordResetView.as_view(), name="accounts-tenant-admin-password-reset"),
    path("users/<uuid:user_id>/activate/", ActivateUserView.as_view(), name="accounts-tenant-user-activate"),
    path("users/<uuid:user_id>/deactivate/", DeactivateUserView.as_view(), name="accounts-tenant-user-deactivate"),
    path("me/", MeView.as_view(), name="accounts-tenant-me"),
    path("me/profile/", UserProfileView.as_view(), name="accounts-tenant-me-profile"),
    path("me/avatar/", AvatarView.as_view(), name="accounts-tenant-me-avatar"),
    path("me/preferences/", UserPreferencesView.as_view(), name="accounts-tenant-me-preferences"),
    path("me/preferences/reset/", ResetPreferencesView.as_view(), name="accounts-tenant-me-preferences-reset"),
    path("me/sessions/revoke-all/", RevokeAllSessionsView.as_view(), name="accounts-tenant-me-sessions-revoke-all"),
    path("users/", include(nested_user_patterns)),
    path("", include(router.urls)),
]


__all__ = [
    "public_auth_urlpatterns",
    "tenant_scoped_urlpatterns",
    "router",
]