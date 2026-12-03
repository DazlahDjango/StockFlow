# apps/catalog/api/permissions/role.py

from apps.catalog.api.permissions.base import CatalogBasePermission
from apps.catalog.access.assertions import CatalogAssertions
from apps.catalog.access.actor import require_catalog_actor
from apps.catalog.exceptions import CatalogPermissionDenied

__all__ = ["CatalogPolicyPermission", "CatalogRequireAnyCatalogPolicy"]


class CatalogPolicyPermission(CatalogBasePermission):
    message = "You do not have permission to perform this catalog action."
    code = "catalog_permission_denied"
    required_policies = ()

    def _get_policies(self, request, view):
        policies = getattr(view, "catalog_required_policies", None)
        if policies is None:
            policies = self.required_policies
        if isinstance(policies, str):
            return (policies,)
        return tuple(policies or ())

    def has_permission(self, request, view):
        policies = self._get_policies(request, view)
        if not policies:
            return True
        actor = require_catalog_actor(request)
        request.catalog_actor = actor
        for policy_code in policies:
            try:
                CatalogAssertions.assert_policy(actor, policy_code)
            except CatalogPermissionDenied as exc:
                return self.deny(code=exc.code, message=exc.message)
        return True


class CatalogRequireAnyCatalogPolicy(CatalogBasePermission):
    message = "You do not have permission to perform this catalog action."
    code = "catalog_permission_denied"
    any_policies = ()

    def _get_policies(self, request, view):
        policies = getattr(view, "catalog_any_policies", None)
        if policies is None:
            policies = self.any_policies
        if isinstance(policies, str):
            return (policies,)
        return tuple(policies or ())

    def has_permission(self, request, view):
        policies = self._get_policies(request, view)
        if not policies:
            return True
        actor = require_catalog_actor(request)
        request.catalog_actor = actor
        for policy_code in policies:
            try:
                CatalogAssertions.assert_policy(actor, policy_code)
                return True
            except CatalogPermissionDenied:
                continue
        return self.deny(code="catalog_permission_denied", message="You do not have permission to perform this catalog action.")