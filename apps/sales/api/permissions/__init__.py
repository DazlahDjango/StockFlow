# apps/sales/api/permissions/__init__.py

from apps.sales.api.permissions.base import SalesBasePermission, IsSalesActor
from apps.sales.api.permissions.role import HasSalesRole
from apps.sales.api.permissions.tenant import IsTenantMatch
from apps.sales.api.permissions.order import (
    CanViewOrders,
    CanCreateOrders,
    CanEditOrders,
    CanSubmitOrders,
    CanApproveOrders,
    CanRejectOrders,
    CanConfirmOrders,
    CanCancelOrders,
    CanHoldOrders,
    CanReleaseOrders,
    CanExportOrders,
    CanOverridePrice,
    CanOverrideDiscount,
)
from apps.sales.api.permissions.reservation import (
    CanViewReservations,
    CanCreateReservations,
    CanReleaseReservations,
)
from apps.sales.api.permissions.fulfilment import (
    CanViewFulfilments,
    CanPickFulfilments,
    CanPackFulfilments,
)
from apps.sales.api.permissions.dispatch import (
    CanViewDispatches,
    CanCreateDispatches,
    CanConfirmDispatches,
    CanCancelDispatches,
)
from apps.sales.api.permissions.return_order import (
    CanViewReturns,
    CanRequestReturns,
    CanApproveReturns,
    CanRejectReturns,
    CanReceiveReturns,
    CanRestockReturns,
    CanWriteOffReturns,
)
from apps.sales.api.permissions.customer import (
    CanViewCustomers,
    CanCreateCustomers,
    CanEditCustomers,
    CanDeleteCustomers,
    CanBlacklistCustomers,
    CanExportCustomers,
)
from apps.sales.api.permissions.policy import (
    CanViewPolicies,
    CanEditPolicies,
)
from apps.sales.api.permissions.note import (
    CanViewNotes,
    CanCreateNotes,
    CanEditNotes,
    CanDeleteNotes,
)
from apps.sales.api.permissions.report import (
    CanViewReports,
    CanExportReports,
)
from apps.sales.api.permissions.ownership import IsOwnerOrAdmin

__all__ = [
    "SalesBasePermission",
    "IsSalesActor",
    "HasSalesRole",
    "IsTenantMatch",
    "CanViewOrders",
    "CanCreateOrders",
    "CanEditOrders",
    "CanSubmitOrders",
    "CanApproveOrders",
    "CanRejectOrders",
    "CanConfirmOrders",
    "CanCancelOrders",
    "CanHoldOrders",
    "CanReleaseOrders",
    "CanExportOrders",
    "CanOverridePrice",
    "CanOverrideDiscount",
    "CanViewReservations",
    "CanCreateReservations",
    "CanReleaseReservations",
    "CanViewFulfilments",
    "CanPickFulfilments",
    "CanPackFulfilments",
    "CanViewDispatches",
    "CanCreateDispatches",
    "CanConfirmDispatches",
    "CanCancelDispatches",
    "CanViewReturns",
    "CanRequestReturns",
    "CanApproveReturns",
    "CanRejectReturns",
    "CanReceiveReturns",
    "CanRestockReturns",
    "CanWriteOffReturns",
    "CanViewCustomers",
    "CanCreateCustomers",
    "CanEditCustomers",
    "CanDeleteCustomers",
    "CanBlacklistCustomers",
    "CanExportCustomers",
    "CanViewPolicies",
    "CanEditPolicies",
    "CanViewNotes",
    "CanCreateNotes",
    "CanEditNotes",
    "CanDeleteNotes",
    "CanViewReports",
    "CanExportReports",
    "IsOwnerOrAdmin",
]