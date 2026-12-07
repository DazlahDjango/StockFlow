# apps/sales/api/permissions/note.py

from apps.sales.access.policies import SalesPolicyCode
from apps.sales.api.permissions.base import SalesBasePermission

__all__ = ["CanViewNotes", "CanCreateNotes", "CanEditNotes", "CanDeleteNotes"]


class CanViewNotes(SalesBasePermission):
    required_policy = SalesPolicyCode.NOTE_VIEW


class CanCreateNotes(SalesBasePermission):
    required_policy = SalesPolicyCode.NOTE_CREATE


class CanEditNotes(SalesBasePermission):
    required_policy = SalesPolicyCode.NOTE_EDIT


class CanDeleteNotes(SalesBasePermission):
    required_policy = SalesPolicyCode.NOTE_DELETE