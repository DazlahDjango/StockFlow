# apps/suppliers/services/context.py

from dataclasses import dataclass, field
from typing import Any, Optional

from apps.common.services.context import current_actor, current_request, current_tenant
from apps.suppliers.access.actor import SupplierActorResolver, require_supplier_actor, resolve_supplier_actor
from apps.suppliers.exceptions import SupplierPermissionDenied

__all__ = ["SupplierServiceContext", "get_context", "require_context"]


@dataclass(frozen=True)
class SupplierServiceContext:
    actor: Any
    tenant: Any
    request: Optional[Any] = None
    metadata: dict = field(default_factory=dict)

    @property
    def tenant_id(self):
        return getattr(self.tenant, "pk", None)

    @property
    def actor_id(self):
        return getattr(self.actor, "user_id", None)

    @property
    def is_tenant_admin(self):
        return bool(getattr(self.actor, "is_tenant_admin", False))

    @property
    def is_tenant_owner(self):
        return bool(getattr(self.actor, "is_tenant_owner", False))

    @property
    def is_platform_admin(self):
        return bool(getattr(self.actor, "is_platform_admin", False))

    def has_permission(self, code):
        if not code:
            return False
        permission_codes = getattr(self.actor, "permission_codes", frozenset())
        return code in permission_codes

    def require_permission(self, code):
        if not self.has_permission(code) and not self.is_tenant_admin and not self.is_tenant_owner and not self.is_platform_admin:
            raise SupplierPermissionDenied(details={"required_permission": code})
        return self


def get_context(*, request=None, actor=None, tenant=None, metadata=None):
    resolved_actor = actor if actor is not None else current_actor()
    resolved_tenant = tenant if tenant is not None else current_tenant()
    resolved_request = request if request is not None else current_request()

    if resolved_actor is None and resolved_request is not None:
        resolved_actor = resolve_supplier_actor(resolved_request)
    if resolved_tenant is None and resolved_request is not None:
        resolved_tenant = getattr(resolved_request, "tenant", None)

    if resolved_actor is None:
        raise SupplierPermissionDenied(details={"reason": "actor_missing"})
    if resolved_tenant is None:
        raise SupplierPermissionDenied(details={"reason": "tenant_missing"})

    actor_tenant_id = getattr(resolved_actor, "tenant_id", None)
    tenant_id = getattr(resolved_tenant, "pk", None)
    if actor_tenant_id and tenant_id and str(actor_tenant_id) != str(tenant_id) and not getattr(resolved_actor, "is_platform_admin", False):
        raise SupplierPermissionDenied(details={"reason": "tenant_mismatch"})

    return SupplierServiceContext(
        actor=resolved_actor,
        tenant=resolved_tenant,
        request=resolved_request,
        metadata=dict(metadata or {}),
    )


def require_context(*, request=None, actor=None, tenant=None, metadata=None):
    if request is not None:
        require_supplier_actor(request)
    return get_context(request=request, actor=actor, tenant=tenant, metadata=metadata)