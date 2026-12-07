# apps/sales/access/policies.py

from apps.accounts.access.policies import Policy, PolicyDecision, PolicyRegistry

__all__ = ["Policy", "PolicyDecision", "PolicyRegistry", "SalesPolicyCode", "SALES_POLICIES", "register_sales_policies"]


class SalesPolicyCode:
    ORDER_VIEW = "sales.order.view"
    ORDER_CREATE = "sales.order.create"
    ORDER_EDIT = "sales.order.edit"
    ORDER_DELETE = "sales.order.delete"
    ORDER_SUBMIT = "sales.order.submit"
    ORDER_APPROVE = "sales.order.approve"
    ORDER_REJECT = "sales.order.reject"
    ORDER_CONFIRM = "sales.order.confirm"
    ORDER_CANCEL = "sales.order.cancel"
    ORDER_HOLD = "sales.order.hold"
    ORDER_RELEASE = "sales.order.release"
    ORDER_EXPORT = "sales.order.export"
    ORDER_PRICE_OVERRIDE = "sales.order.price_override"
    ORDER_DISCOUNT_OVERRIDE = "sales.order.discount_override"
    RESERVATION_VIEW = "sales.reservation.view"
    RESERVATION_CREATE = "sales.reservation.create"
    RESERVATION_RELEASE = "sales.reservation.release"
    FULFILMENT_VIEW = "sales.fulfilment.view"
    FULFILMENT_PICK = "sales.fulfilment.pick"
    FULFILMENT_PACK = "sales.fulfilment.pack"
    DISPATCH_VIEW = "sales.dispatch.view"
    DISPATCH_CREATE = "sales.dispatch.create"
    DISPATCH_CONFIRM = "sales.dispatch.confirm"
    DISPATCH_CANCEL = "sales.dispatch.cancel"
    RETURN_VIEW = "sales.return.view"
    RETURN_REQUEST = "sales.return.request"
    RETURN_APPROVE = "sales.return.approve"
    RETURN_REJECT = "sales.return.reject"
    RETURN_RECEIVE = "sales.return.receive"
    RETURN_RESTOCK = "sales.return.restock"
    RETURN_WRITE_OFF = "sales.return.write_off"
    CUSTOMER_VIEW = "sales.customer.view"
    CUSTOMER_CREATE = "sales.customer.create"
    CUSTOMER_EDIT = "sales.customer.edit"
    CUSTOMER_DELETE = "sales.customer.delete"
    CUSTOMER_BLACKLIST = "sales.customer.blacklist"
    CUSTOMER_EXPORT = "sales.customer.export"
    POLICY_VIEW = "sales.policy.view"
    POLICY_EDIT = "sales.policy.edit"
    NOTE_VIEW = "sales.note.view"
    NOTE_CREATE = "sales.note.create"
    NOTE_EDIT = "sales.note.edit"
    NOTE_DELETE = "sales.note.delete"
    REPORT_VIEW = "sales.report.view"
    REPORT_EXPORT = "sales.report.export"


SALES_POLICIES = (
    Policy(code=SalesPolicyCode.ORDER_VIEW, description="View sales orders", required_permissions=frozenset({SalesPolicyCode.ORDER_VIEW})),
    Policy(code=SalesPolicyCode.ORDER_CREATE, description="Create a sales order", required_permissions=frozenset({SalesPolicyCode.ORDER_CREATE})),
    Policy(code=SalesPolicyCode.ORDER_EDIT, description="Edit a sales order", required_permissions=frozenset({SalesPolicyCode.ORDER_EDIT})),
    Policy(code=SalesPolicyCode.ORDER_DELETE, description="Soft-delete a sales order", required_permissions=frozenset({SalesPolicyCode.ORDER_DELETE}), requires_admin=True),
    Policy(code=SalesPolicyCode.ORDER_SUBMIT, description="Submit a sales order for approval", required_permissions=frozenset({SalesPolicyCode.ORDER_SUBMIT})),
    Policy(code=SalesPolicyCode.ORDER_APPROVE, description="Approve a submitted sales order", required_permissions=frozenset({SalesPolicyCode.ORDER_APPROVE}), requires_admin=True),
    Policy(code=SalesPolicyCode.ORDER_REJECT, description="Reject a submitted sales order", required_permissions=frozenset({SalesPolicyCode.ORDER_REJECT}), requires_admin=True),
    Policy(code=SalesPolicyCode.ORDER_CONFIRM, description="Confirm a sales order", required_permissions=frozenset({SalesPolicyCode.ORDER_CONFIRM})),
    Policy(code=SalesPolicyCode.ORDER_CANCEL, description="Cancel a sales order", required_permissions=frozenset({SalesPolicyCode.ORDER_CANCEL})),
    Policy(code=SalesPolicyCode.ORDER_HOLD, description="Place a sales order on hold", required_permissions=frozenset({SalesPolicyCode.ORDER_HOLD})),
    Policy(code=SalesPolicyCode.ORDER_RELEASE, description="Release a sales order from hold", required_permissions=frozenset({SalesPolicyCode.ORDER_RELEASE})),
    Policy(code=SalesPolicyCode.ORDER_EXPORT, description="Export sales orders", required_permissions=frozenset({SalesPolicyCode.ORDER_EXPORT}), requires_admin=True),
    Policy(code=SalesPolicyCode.ORDER_PRICE_OVERRIDE, description="Override sales order line price", required_permissions=frozenset({SalesPolicyCode.ORDER_PRICE_OVERRIDE}), requires_admin=True),
    Policy(code=SalesPolicyCode.ORDER_DISCOUNT_OVERRIDE, description="Override sales order discount", required_permissions=frozenset({SalesPolicyCode.ORDER_DISCOUNT_OVERRIDE}), requires_admin=True),
    Policy(code=SalesPolicyCode.RESERVATION_VIEW, description="View reservations", required_permissions=frozenset({SalesPolicyCode.RESERVATION_VIEW})),
    Policy(code=SalesPolicyCode.RESERVATION_CREATE, description="Create a reservation", required_permissions=frozenset({SalesPolicyCode.RESERVATION_CREATE})),
    Policy(code=SalesPolicyCode.RESERVATION_RELEASE, description="Release a reservation", required_permissions=frozenset({SalesPolicyCode.RESERVATION_RELEASE})),
    Policy(code=SalesPolicyCode.FULFILMENT_VIEW, description="View fulfilments", required_permissions=frozenset({SalesPolicyCode.FULFILMENT_VIEW})),
    Policy(code=SalesPolicyCode.FULFILMENT_PICK, description="Pick a fulfilment", required_permissions=frozenset({SalesPolicyCode.FULFILMENT_PICK})),
    Policy(code=SalesPolicyCode.FULFILMENT_PACK, description="Pack a fulfilment", required_permissions=frozenset({SalesPolicyCode.FULFILMENT_PACK})),
    Policy(code=SalesPolicyCode.DISPATCH_VIEW, description="View dispatches", required_permissions=frozenset({SalesPolicyCode.DISPATCH_VIEW})),
    Policy(code=SalesPolicyCode.DISPATCH_CREATE, description="Create a dispatch", required_permissions=frozenset({SalesPolicyCode.DISPATCH_CREATE})),
    Policy(code=SalesPolicyCode.DISPATCH_CONFIRM, description="Confirm a dispatch", required_permissions=frozenset({SalesPolicyCode.DISPATCH_CONFIRM})),
    Policy(code=SalesPolicyCode.DISPATCH_CANCEL, description="Cancel a dispatch", required_permissions=frozenset({SalesPolicyCode.DISPATCH_CANCEL})),
    Policy(code=SalesPolicyCode.RETURN_VIEW, description="View sales returns", required_permissions=frozenset({SalesPolicyCode.RETURN_VIEW})),
    Policy(code=SalesPolicyCode.RETURN_REQUEST, description="Request a sales return", required_permissions=frozenset({SalesPolicyCode.RETURN_REQUEST})),
    Policy(code=SalesPolicyCode.RETURN_APPROVE, description="Approve a sales return", required_permissions=frozenset({SalesPolicyCode.RETURN_APPROVE}), requires_admin=True),
    Policy(code=SalesPolicyCode.RETURN_REJECT, description="Reject a sales return", required_permissions=frozenset({SalesPolicyCode.RETURN_REJECT}), requires_admin=True),
    Policy(code=SalesPolicyCode.RETURN_RECEIVE, description="Receive a returned shipment", required_permissions=frozenset({SalesPolicyCode.RETURN_RECEIVE})),
    Policy(code=SalesPolicyCode.RETURN_RESTOCK, description="Restock returned items", required_permissions=frozenset({SalesPolicyCode.RETURN_RESTOCK})),
    Policy(code=SalesPolicyCode.RETURN_WRITE_OFF, description="Write off returned items", required_permissions=frozenset({SalesPolicyCode.RETURN_WRITE_OFF}), requires_admin=True),
    Policy(code=SalesPolicyCode.CUSTOMER_VIEW, description="View customers", required_permissions=frozenset({SalesPolicyCode.CUSTOMER_VIEW})),
    Policy(code=SalesPolicyCode.CUSTOMER_CREATE, description="Create a customer", required_permissions=frozenset({SalesPolicyCode.CUSTOMER_CREATE})),
    Policy(code=SalesPolicyCode.CUSTOMER_EDIT, description="Edit a customer", required_permissions=frozenset({SalesPolicyCode.CUSTOMER_EDIT})),
    Policy(code=SalesPolicyCode.CUSTOMER_DELETE, description="Soft-delete a customer", required_permissions=frozenset({SalesPolicyCode.CUSTOMER_DELETE}), requires_admin=True),
    Policy(code=SalesPolicyCode.CUSTOMER_BLACKLIST, description="Blacklist a customer", required_permissions=frozenset({SalesPolicyCode.CUSTOMER_BLACKLIST}), requires_admin=True),
    Policy(code=SalesPolicyCode.CUSTOMER_EXPORT, description="Export customers", required_permissions=frozenset({SalesPolicyCode.CUSTOMER_EXPORT}), requires_admin=True),
    Policy(code=SalesPolicyCode.POLICY_VIEW, description="View sales policies", required_permissions=frozenset({SalesPolicyCode.POLICY_VIEW})),
    Policy(code=SalesPolicyCode.POLICY_EDIT, description="Edit sales policies", required_permissions=frozenset({SalesPolicyCode.POLICY_EDIT}), requires_admin=True),
    Policy(code=SalesPolicyCode.NOTE_VIEW, description="View sales notes", required_permissions=frozenset({SalesPolicyCode.NOTE_VIEW})),
    Policy(code=SalesPolicyCode.NOTE_CREATE, description="Create a sales note", required_permissions=frozenset({SalesPolicyCode.NOTE_CREATE})),
    Policy(code=SalesPolicyCode.NOTE_EDIT, description="Edit a sales note", required_permissions=frozenset({SalesPolicyCode.NOTE_EDIT})),
    Policy(code=SalesPolicyCode.NOTE_DELETE, description="Soft-delete a sales note", required_permissions=frozenset({SalesPolicyCode.NOTE_DELETE}), requires_admin=True),
    Policy(code=SalesPolicyCode.REPORT_VIEW, description="View sales reports", required_permissions=frozenset({SalesPolicyCode.REPORT_VIEW})),
    Policy(code=SalesPolicyCode.REPORT_EXPORT, description="Export sales reports", required_permissions=frozenset({SalesPolicyCode.REPORT_EXPORT}), requires_admin=True),
)


def register_sales_policies():
    for policy in SALES_POLICIES:
        PolicyRegistry.register(policy)