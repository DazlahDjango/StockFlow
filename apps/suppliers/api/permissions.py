# apps/suppliers/api/permissions.py

from apps.accounts.api.permissions import BaseAPIPermission, IsAuthenticated
from apps.suppliers.access.assertions import SupplierAssertions
from apps.suppliers.exceptions import SupplierPermissionDenied

__all__ = [
    "CanApproveSupplierDocument",
    "CanCreateSupplier",
    "CanDeleteSupplier",
    "CanExportSuppliers",
    "CanImportSuppliers",
    "CanManageSupplierBankAccounts",
    "CanManageSupplierCategories",
    "CanManageSupplierQuotas",
    "CanManageSupplierSettings",
    "CanSetPrimaryContact",
    "CanUpdateSupplier",
    "CanViewSupplier",
    "CanViewSupplierBankAccountSensitive",
    "CanViewSupplierNotesRestricted",
    "CanViewSuppliers",
    "IsSupplierCategoryManager",
    "IsSupplierTenantMember",
]


def _actor_has_any_permission(actor, *codes):
    if actor is None:
        return False
    if getattr(actor, "is_tenant_owner", False) or getattr(actor, "is_tenant_admin", False):
        return True
    permissions = getattr(actor, "permission_codes", frozenset())
    return any(code in permissions for code in codes)


def _actor_is_member(actor, request):
    if actor is None or not getattr(actor, "is_authenticated", False):
        return False
    tenant = getattr(request, "tenant", None)
    if tenant is None:
        return False
    actor_tenant_id = getattr(actor, "tenant_id", None)
    if actor_tenant_id is None:
        return False
    return str(actor_tenant_id) == str(getattr(tenant, "pk", ""))


class IsSupplierTenantMember(BaseAPIPermission):
    code = "supplier_not_tenant_member"
    message = "You are not a member of this tenant."

    def has_permission(self, request, view):
        actor = self.resolve_actor(request)
        if actor is None or not getattr(actor, "is_authenticated", False):
            return self.deny(code="not_authenticated", message="Authentication required.")
        if not _actor_is_member(actor, request):
            return self.deny(code="supplier_not_tenant_member", message="You are not a member of this tenant.")
        return True


class CanViewSuppliers(BaseAPIPermission):
    code = "supplier_view_denied"
    message = "You do not have permission to view suppliers."

    def has_permission(self, request, view):
        actor = self.resolve_actor(request)
        if not _actor_is_member(actor, request):
            return self.deny(code="supplier_not_tenant_member", message="You are not a member of this tenant.")
        if not _actor_has_any_permission(actor, "supplier.supplier.view", "supplier.lookup.view"):
            return self.deny(code=self.code, message=self.message)
        return True


class CanViewSupplier(CanViewSuppliers):
    def has_object_permission(self, request, view, obj):
        actor = self.resolve_actor(request)
        if actor is None:
            return False
        try:
            SupplierAssertions.assert_supplier_in_tenant(actor, obj)
        except SupplierPermissionDenied:
            return False
        return True


class CanCreateSupplier(BaseAPIPermission):
    code = "supplier_create_denied"
    message = "You do not have permission to create suppliers."

    def has_permission(self, request, view):
        actor = self.resolve_actor(request)
        if not _actor_is_member(actor, request):
            return self.deny(code="supplier_not_tenant_member", message="You are not a member of this tenant.")
        if not _actor_has_any_permission(actor, "supplier.supplier.create"):
            return self.deny(code=self.code, message=self.message)
        return True


class CanUpdateSupplier(BaseAPIPermission):
    code = "supplier_update_denied"
    message = "You do not have permission to update suppliers."

    def has_permission(self, request, view):
        actor = self.resolve_actor(request)
        if not _actor_is_member(actor, request):
            return self.deny(code="supplier_not_tenant_member", message="You are not a member of this tenant.")
        if not _actor_has_any_permission(actor, "supplier.supplier.update"):
            return self.deny(code=self.code, message=self.message)
        return True

    def has_object_permission(self, request, view, obj):
        actor = self.resolve_actor(request)
        if actor is None:
            return False
        try:
            SupplierAssertions.assert_supplier_in_tenant(actor, obj)
            SupplierAssertions.assert_supplier_mutable(obj)
        except SupplierPermissionDenied:
            return False
        return True


class CanDeleteSupplier(BaseAPIPermission):
    code = "supplier_delete_denied"
    message = "You do not have permission to delete suppliers."

    def has_permission(self, request, view):
        actor = self.resolve_actor(request)
        if not _actor_is_member(actor, request):
            return self.deny(code="supplier_not_tenant_member", message="You are not a member of this tenant.")
        if not _actor_has_any_permission(actor, "supplier.supplier.delete"):
            return self.deny(code=self.code, message=self.message)
        return True


class CanApproveSupplierDocument(BaseAPIPermission):
    code = "supplier_document_approve_denied"
    message = "You do not have permission to approve supplier documents."

    def has_permission(self, request, view):
        actor = self.resolve_actor(request)
        if not _actor_is_member(actor, request):
            return self.deny(code="supplier_not_tenant_member", message="You are not a member of this tenant.")
        if not _actor_has_any_permission(actor, "supplier.document.approve", "supplier.document.reject"):
            return self.deny(code=self.code, message=self.message)
        return True


class CanManageSupplierCategories(BaseAPIPermission):
    code = "supplier_category_manage_denied"
    message = "You do not have permission to manage supplier categories."

    def has_permission(self, request, view):
        actor = self.resolve_actor(request)
        if not _actor_is_member(actor, request):
            return self.deny(code="supplier_not_tenant_member", message="You are not a member of this tenant.")
        if not _actor_has_any_permission(actor, "supplier.category.view"):
            return self.deny(code=self.code, message=self.message)
        return True


IsSupplierCategoryManager = CanManageSupplierCategories


class CanManageSupplierBankAccounts(BaseAPIPermission):
    code = "supplier_bank_account_manage_denied"
    message = "You do not have permission to manage supplier bank accounts."

    def has_permission(self, request, view):
        actor = self.resolve_actor(request)
        if not _actor_is_member(actor, request):
            return self.deny(code="supplier_not_tenant_member", message="You are not a member of this tenant.")
        if not _actor_has_any_permission(
            actor,
            "supplier.bank_account.create",
            "supplier.bank_account.update",
            "supplier.bank_account.delete",
            "supplier.bank_account.verify",
        ):
            return self.deny(code=self.code, message=self.message)
        return True


class CanViewSupplierBankAccountSensitive(BaseAPIPermission):
    code = "supplier_bank_account_sensitive_denied"
    message = "You do not have permission to view sensitive bank account data."

    def has_permission(self, request, view):
        actor = self.resolve_actor(request)
        if not _actor_is_member(actor, request):
            return self.deny(code="supplier_not_tenant_member", message="You are not a member of this tenant.")
        if getattr(actor, "is_tenant_owner", False) or getattr(actor, "is_tenant_admin", False):
            return True
        permissions = getattr(actor, "permission_codes", frozenset())
        if "supplier.bank_account.view_sensitive" not in permissions:
            return self.deny(code=self.code, message=self.message)
        return True


class CanViewSupplierNotesRestricted(BaseAPIPermission):
    code = "supplier_note_restricted_denied"
    message = "You do not have permission to view restricted supplier notes."

    def has_permission(self, request, view):
        actor = self.resolve_actor(request)
        if not _actor_is_member(actor, request):
            return self.deny(code="supplier_not_tenant_member", message="You are not a member of this tenant.")
        if getattr(actor, "is_tenant_owner", False) or getattr(actor, "is_tenant_admin", False):
            return True
        permissions = getattr(actor, "permission_codes", frozenset())
        if not ({"supplier.note.view_restricted", "supplier.note.view_finance"} & permissions):
            return self.deny(code=self.code, message=self.message)
        return True


class CanSetPrimaryContact(BaseAPIPermission):
    code = "supplier_contact_primary_denied"
    message = "You do not have permission to set the primary contact."

    def has_permission(self, request, view):
        actor = self.resolve_actor(request)
        if not _actor_is_member(actor, request):
            return self.deny(code="supplier_not_tenant_member", message="You are not a member of this tenant.")
        if not _actor_has_any_permission(actor, "supplier.contact.set_primary"):
            return self.deny(code=self.code, message=self.message)
        return True


class CanManageSupplierSettings(BaseAPIPermission):
    code = "supplier_setting_manage_denied"
    message = "You do not have permission to manage supplier settings."

    def has_permission(self, request, view):
        actor = self.resolve_actor(request)
        if not _actor_is_member(actor, request):
            return self.deny(code="supplier_not_tenant_member", message="You are not a member of this tenant.")
        if not _actor_has_any_permission(actor, "supplier.setting.manage"):
            return self.deny(code=self.code, message=self.message)
        return True


class CanManageSupplierQuotas(BaseAPIPermission):
    code = "supplier_quota_manage_denied"
    message = "You do not have permission to manage supplier quotas."

    def has_permission(self, request, view):
        actor = self.resolve_actor(request)
        if not _actor_is_member(actor, request):
            return self.deny(code="supplier_not_tenant_member", message="You are not a member of this tenant.")
        if not _actor_has_any_permission(actor, "supplier.quota.manage"):
            return self.deny(code=self.code, message=self.message)
        return True


class CanExportSuppliers(BaseAPIPermission):
    code = "supplier_export_denied"
    message = "You do not have permission to export suppliers."

    def has_permission(self, request, view):
        actor = self.resolve_actor(request)
        if not _actor_is_member(actor, request):
            return self.deny(code="supplier_not_tenant_member", message="You are not a member of this tenant.")
        if not _actor_has_any_permission(actor, "supplier.export"):
            return self.deny(code=self.code, message=self.message)
        return True


class CanImportSuppliers(BaseAPIPermission):
    code = "supplier_import_denied"
    message = "You do not have permission to import suppliers."

    def has_permission(self, request, view):
        actor = self.resolve_actor(request)
        if not _actor_is_member(actor, request):
            return self.deny(code="supplier_not_tenant_member", message="You are not a member of this tenant.")
        if not _actor_has_any_permission(actor, "supplier.import"):
            return self.deny(code=self.code, message=self.message)
        return True