from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.forms import AdminPasswordChangeForm, UserChangeForm, UserCreationForm
from django.utils.translation import gettext_lazy as _

from apps.accounts.constants import APIKeyStatus, LoginAttemptResult, MFAStatus, PasswordResetStatus, SessionStatus, UserStatus, VerificationStatus
from apps.accounts.models.api_key import APIKey
from apps.accounts.models.email_verification import EmailVerification
from apps.accounts.models.login_attempt import LoginAttempt
from apps.accounts.models.mfa import MFADevice
from apps.accounts.models.password_history import PasswordHistory
from apps.accounts.models.password_reset import PasswordReset
from apps.accounts.models.permission import Permission, RolePermission
from apps.accounts.models.preferences import UserPreferences
from apps.accounts.models.profile import UserProfile
from apps.accounts.models.role import Role
from apps.accounts.models.session import Session
from apps.accounts.models.user import User


class CustomUserChangeForm(UserChangeForm):
    class Meta(UserChangeForm.Meta):
        model = User
        fields = "__all__"


class CustomUserCreationForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("email", "username", "user_type")


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    form = CustomUserChangeForm
    add_form = CustomUserCreationForm
    change_password_form = AdminPasswordChangeForm
    list_display = ("email", "username", "user_type", "status", "is_active", "is_email_verified", "is_mfa_enabled", "created_at")
    list_filter = ("user_type", "status", "is_active", "is_email_verified", "is_mfa_enabled", "is_staff", "is_superuser")
    search_fields = ("email", "username", "first_name", "last_name", "phone_number")
    ordering = ("-created_at",)
    readonly_fields = ("id", "created_at", "updated_at", "last_login_at", "last_login_ip", "last_activity_at", "password_changed_at", "email_verified_at", "phone_verified_at")
    fieldsets = (
        (None, {"fields": ("id", "email", "username", "password")}),
        (_("Personal info"), {"fields": ("first_name", "last_name", "phone_number", "gender", "date_of_birth", "avatar")}),
        (_("Account"), {"fields": ("user_type", "status", "is_active", "is_staff", "is_superuser", "is_email_verified", "is_phone_verified", "is_mfa_enabled", "timezone", "locale")}),
        (_("Security"), {"fields": ("last_login_at", "last_login_ip", "last_activity_at", "password_changed_at", "email_verified_at", "phone_verified_at", "failed_login_count", "locked_until")}),
        (_("Legal"), {"fields": ("accepted_terms_at", "accepted_privacy_at")}),
        (_("Timestamps"), {"fields": ("created_at", "updated_at", "created_by", "updated_by", "is_deleted", "deleted_at", "deleted_by")}),
    )
    add_fieldsets = (
        (None, {"classes": ("wide",), "fields": ("email", "username", "user_type", "password1", "password2")}),
    )
    filter_horizontal = ()
    filter_vertical = ()


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "display_name", "job_title", "department", "country", "updated_at")
    search_fields = ("user__email", "user__username", "display_name", "job_title", "department")
    readonly_fields = ("id", "created_at", "updated_at", "created_by", "updated_by")
    autocomplete_fields = ("user",)


@admin.register(UserPreferences)
class UserPreferencesAdmin(admin.ModelAdmin):
    list_display = ("user", "language", "timezone", "theme", "digest_frequency", "security_alerts", "marketing_opt_in")
    search_fields = ("user__email", "user__username")
    readonly_fields = ("id", "created_at", "updated_at", "created_by", "updated_by")
    autocomplete_fields = ("user",)

class RolePermissionInline(admin.TabularInline):
    model = RolePermission
    extra = 1
    autocomplete_fields = ["permission"] 

@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display = ("code", "name", "tenant", "user_type", "is_system", "is_default", "is_active")
    list_filter = ("user_type", "is_system", "is_default", "is_active")
    search_fields = ("code", "name", "tenant__slug")
    readonly_fields = ("id", "created_at", "updated_at", "created_by", "updated_by")
    inlines = [RolePermissionInline]


@admin.register(Permission)
class PermissionAdmin(admin.ModelAdmin):
    list_display = ("code", "name", "resource", "action", "tenant", "is_system", "is_active")
    list_filter = ("is_system", "is_active", "resource", "action")
    search_fields = ("code", "name", "resource", "action")
    readonly_fields = ("id", "created_at", "updated_at", "created_by", "updated_by")


@admin.register(RolePermission)
class RolePermissionAdmin(admin.ModelAdmin):
    list_display = ("role", "permission", "granted_at", "granted_by")
    search_fields = ("role__code", "permission__code")
    readonly_fields = ("id", "granted_at")


@admin.register(Session)
class SessionAdmin(admin.ModelAdmin):
    list_display = ("user", "tenant", "status", "device_id", "ip_address", "issued_at", "expires_at", "last_activity_at")
    list_filter = ("status", "revoke_reason")
    search_fields = ("user__email", "user__username", "token_jti", "device_id", "ip_address")
    readonly_fields = ("id", "token_jti", "refresh_jti", "issued_at", "last_activity_at", "expires_at", "revoked_at", "logged_out_at", "created_at", "updated_at")
    autocomplete_fields = ("user",)


@admin.register(MFADevice)
class MFADeviceAdmin(admin.ModelAdmin):
    list_display = ("user", "tenant", "mfa_type", "is_primary", "is_active", "confirmed_at", "last_used_at")
    list_filter = ("mfa_type", "is_primary", "is_active")
    search_fields = ("user__email", "user__username", "name")
    readonly_fields = ("id", "totp_secret", "backup_codes", "confirmed_at", "last_used_at", "created_at", "updated_at")
    autocomplete_fields = ("user",)


@admin.register(LoginAttempt)
class LoginAttemptAdmin(admin.ModelAdmin):
    list_display = ("email", "result", "ip_address", "failure_reason", "created_at")
    list_filter = ("result",)
    search_fields = ("email", "ip_address", "user__email", "user__username")
    readonly_fields = ("id", "email", "user", "result", "ip_address", "user_agent", "device_id", "failure_reason", "metadata", "created_at")
    autocomplete_fields = ("user",)


@admin.register(PasswordHistory)
class PasswordHistoryAdmin(admin.ModelAdmin):
    list_display = ("user", "change_reason", "created_at", "changed_by")
    list_filter = ("change_reason",)
    search_fields = ("user__email", "user__username")
    readonly_fields = ("id", "user", "password_hash", "change_reason", "changed_by", "created_at")
    autocomplete_fields = ("user", "changed_by")


@admin.register(EmailVerification)
class EmailVerificationAdmin(admin.ModelAdmin):
    list_display = ("email", "status", "attempts", "expires_at", "verified_at", "created_at")
    list_filter = ("status",)
    search_fields = ("email", "user__email", "user__username")
    readonly_fields = ("id", "token_hash", "ip_address", "user_agent", "created_at", "updated_at")
    autocomplete_fields = ("user",)


@admin.register(PasswordReset)
class PasswordResetAdmin(admin.ModelAdmin):
    list_display = ("email", "status", "attempts", "expires_at", "used_at", "created_at")
    list_filter = ("status",)
    search_fields = ("email", "user__email", "user__username")
    readonly_fields = ("id", "token_hash", "ip_address", "user_agent", "created_at", "updated_at")
    autocomplete_fields = ("user",)


@admin.register(APIKey)
class APIKeyAdmin(admin.ModelAdmin):
    list_display = ("prefix", "name", "user", "tenant", "status", "last_used_at", "expires_at", "created_at")
    list_filter = ("status",)
    search_fields = ("prefix", "name", "user__email", "user__username", "tenant__slug")
    readonly_fields = ("id", "key_hash", "prefix", "last_used_at", "last_used_ip", "revoked_at", "created_at", "updated_at")
    autocomplete_fields = ("user",)