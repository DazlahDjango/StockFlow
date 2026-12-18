from __future__ import annotations

from rest_framework.throttling import ScopedRateThrottle, SimpleRateThrottle, UserRateThrottle


class ConfigsBaseThrottle(UserRateThrottle):
    scope = "configs_base"
    rate = "300/min"

    def get_cache_key(self, request, view):
        if not getattr(request, "user", None) or not request.user.is_authenticated:
            return None
        return self.cache_format % {"scope": self.scope, "ident": request.user.pk}


class ConfigsReadThrottle(UserRateThrottle):
    scope = "configs_read"
    rate = "600/min"

    def get_cache_key(self, request, view):
        if not getattr(request, "user", None) or not request.user.is_authenticated:
            return None
        return self.cache_format % {"scope": self.scope, "ident": request.user.pk}


class ConfigsWriteThrottle(UserRateThrottle):
    scope = "configs_write"
    rate = "120/min"

    def get_cache_key(self, request, view):
        if not getattr(request, "user", None) or not request.user.is_authenticated:
            return None
        return self.cache_format % {"scope": self.scope, "ident": request.user.pk}


class ConfigsAdminThrottle(UserRateThrottle):
    scope = "configs_admin"
    rate = "60/min"

    def get_cache_key(self, request, view):
        if not getattr(request, "user", None) or not request.user.is_authenticated:
            return None
        return self.cache_format % {"scope": self.scope, "ident": request.user.pk}


class ConfigsHealthThrottle(SimpleRateThrottle):
    scope = "configs_health"
    rate = "120/min"

    def get_cache_key(self, request, view):
        ident = self.get_ident(request)
        return self.cache_format % {"scope": self.scope, "ident": ident}


class ConfigsBackupThrottle(UserRateThrottle):
    scope = "configs_backup"
    rate = "30/min"

    def get_cache_key(self, request, view):
        if not getattr(request, "user", None) or not request.user.is_authenticated:
            return None
        return self.cache_format % {"scope": self.scope, "ident": request.user.pk}


class ConfigsRecoveryThrottle(UserRateThrottle):
    scope = "configs_recovery"
    rate = "10/min"

    def get_cache_key(self, request, view):
        if not getattr(request, "user", None) or not request.user.is_authenticated:
            return None
        return self.cache_format % {"scope": self.scope, "ident": request.user.pk}


class ConfigsEncryptionThrottle(UserRateThrottle):
    scope = "configs_encryption"
    rate = "30/min"

    def get_cache_key(self, request, view):
        if not getattr(request, "user", None) or not request.user.is_authenticated:
            return None
        return self.cache_format % {"scope": self.scope, "ident": request.user.pk}


class ConfigsDatabaseThrottle(UserRateThrottle):
    scope = "configs_database"
    rate = "20/min"

    def get_cache_key(self, request, view):
        if not getattr(request, "user", None) or not request.user.is_authenticated:
            return None
        return self.cache_format % {"scope": self.scope, "ident": request.user.pk}


class ConfigsAuditThrottle(UserRateThrottle):
    scope = "configs_audit"
    rate = "60/min"

    def get_cache_key(self, request, view):
        if not getattr(request, "user", None) or not request.user.is_authenticated:
            return None
        return self.cache_format % {"scope": self.scope, "ident": request.user.pk}


class ConfigsExportThrottle(UserRateThrottle):
    scope = "configs_export"
    rate = "10/min"

    def get_cache_key(self, request, view):
        if not getattr(request, "user", None) or not request.user.is_authenticated:
            return None
        return self.cache_format % {"scope": self.scope, "ident": request.user.pk}


class ConfigsScopedThrottle(ScopedRateThrottle):
    scope_attr = "configs_throttle_scope"


THROTTLE_SCOPES = {
    "configs_base": "300/min",
    "configs_read": "600/min",
    "configs_write": "120/min",
    "configs_admin": "60/min",
    "configs_health": "120/min",
    "configs_backup": "30/min",
    "configs_recovery": "10/min",
    "configs_encryption": "30/min",
    "configs_database": "20/min",
    "configs_audit": "60/min",
    "configs_export": "10/min",
}