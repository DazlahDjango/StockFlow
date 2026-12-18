from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from apps.configs.constants import SystemActor


@dataclass(frozen=True)
class ConfigsActor:
    actor_id: str
    actor_type: str = "user"
    email: str = ""
    role_codes: frozenset[str] = field(default_factory=frozenset)
    is_platform_superadmin: bool = False
    is_system: bool = False
    ip_address: str = ""
    user_agent: str = ""
    session_id: str = ""
    auth_method: str = "jwt"
    correlation_id: str = ""

    @classmethod
    def from_user(cls, user: Any, *, correlation_id: str = "", ip_address: str = "", user_agent: str = "", session_id: str = "", auth_method: str = "jwt") -> "ConfigsActor":
        return cls(actor_id=str(getattr(user, "id", "")), actor_type="user", email=getattr(user, "email", "") or "", role_codes=frozenset(getattr(user, "role_codes", frozenset()) or frozenset()), is_platform_superadmin=bool(getattr(user, "is_platform_superadmin", False)), is_system=False, ip_address=ip_address or getattr(user, "_ip_address", "") or "", user_agent=user_agent or "", session_id=session_id or "", auth_method=auth_method, correlation_id=correlation_id)

    @classmethod
    def from_request(cls, request: Any, *, correlation_id: str = "") -> "ConfigsActor":
        existing = getattr(request, "configs_actor", None)
        if isinstance(existing, cls):
            return existing
        user = getattr(request, "user", None)
        if user is not None and getattr(user, "is_authenticated", False):
            return cls.from_user(user, correlation_id=correlation_id or getattr(request, "correlation_id", "") or "", ip_address=getattr(request, "client_ip", "") or "", user_agent=getattr(request, "client_user_agent", "") or "", session_id=getattr(request, "session_id", "") or "", auth_method=getattr(request, "auth_method", "jwt") or "jwt")
        return cls.system(correlation_id=correlation_id)

    @classmethod
    def system(cls, *, correlation_id: str = "", source: str = "system") -> "ConfigsActor":
        return cls(actor_id=SystemActor.SYSTEM_USER_ID, actor_type="system", email=SystemActor.SYSTEM_EMAIL, role_codes=frozenset({SystemActor.SYSTEM_ROLE_CODE}), is_platform_superadmin=True, is_system=True, auth_method=source, correlation_id=correlation_id)

    def is_user(self) -> bool:
        return self.actor_type == "user" and not self.is_system

    def is_platform(self) -> bool:
        return self.is_platform_superadmin

    def to_audit_fields(self) -> dict[str, Any]:
        return {"actor_id": self.actor_id, "actor_type": self.actor_type, "ip": self.ip_address, "user_agent": self.user_agent, "correlation_id": self.correlation_id}