import pytest
from apps.accounts.exceptions import PermissionDeniedError
from apps.procurement.exceptions import (
    ProcurementPermissionDenied,
    PurchaseOrderNotFoundError,
    PurchaseRequestNotFoundError,
)
from apps.procurement.services.purchase_order import (
    approve_purchase_order,
    cancel_purchase_order,
    submit_purchase_order,
    update_purchase_order,
)
from apps.procurement.services.purchase_request import (
    cancel_purchase_request,
    submit_purchase_request,
    update_purchase_request,
)


pytestmark = pytest.mark.django_db


def test_update_purchase_request_rejects_cross_tenant(actor, other_tenant, purchase_request):
    purchase_request.tenant = other_tenant
    purchase_request.save(update_fields=["tenant"])
    with pytest.raises((ProcurementPermissionDenied, PermissionDeniedError)):
        update_purchase_request(actor=actor, purchase_request=purchase_request, data={"title": "Hijack"})


def test_submit_purchase_request_rejects_cross_tenant(actor, other_tenant, purchase_request):
    purchase_request.tenant = other_tenant
    purchase_request.save(update_fields=["tenant"])
    with pytest.raises((ProcurementPermissionDenied, PermissionDeniedError)):
        submit_purchase_request(actor=actor, purchase_request=purchase_request)


def test_cancel_purchase_request_rejects_cross_tenant(actor, other_tenant, purchase_request):
    purchase_request.tenant = other_tenant
    purchase_request.save(update_fields=["tenant"])
    with pytest.raises((ProcurementPermissionDenied, PermissionDeniedError)):
        cancel_purchase_request(actor=actor, purchase_request=purchase_request, reason="x")


def test_update_purchase_order_rejects_cross_tenant(actor, other_tenant, purchase_order):
    purchase_order.tenant = other_tenant
    purchase_order.save(update_fields=["tenant"])
    with pytest.raises((ProcurementPermissionDenied, PermissionDeniedError)):
        update_purchase_order(actor=actor, purchase_order=purchase_order, data={"notes": "hijack"})


def test_submit_purchase_order_rejects_cross_tenant(actor, other_tenant, purchase_order):
    purchase_order.tenant = other_tenant
    purchase_order.save(update_fields=["tenant"])
    with pytest.raises((ProcurementPermissionDenied, PermissionDeniedError)):
        submit_purchase_order(actor=actor, purchase_order=purchase_order)


def test_approve_purchase_order_rejects_cross_tenant(actor, other_tenant, purchase_order):
    submit_purchase_order(actor=actor, purchase_order=purchase_order)
    purchase_order.tenant = other_tenant
    purchase_order.save(update_fields=["tenant"])
    with pytest.raises((ProcurementPermissionDenied, PermissionDeniedError)):
        approve_purchase_order(actor=actor, purchase_order=purchase_order)


def test_cancel_purchase_order_rejects_cross_tenant(actor, other_tenant, purchase_order):
    purchase_order.tenant = other_tenant
    purchase_order.save(update_fields=["tenant"])
    with pytest.raises((ProcurementPermissionDenied, PermissionDeniedError)):
        cancel_purchase_order(actor=actor, purchase_order=purchase_order, reason="x")


def test_create_purchase_request_rejects_cross_tenant_warehouse(actor, tenant, other_warehouse, product):
    from decimal import Decimal
    from apps.procurement.services.purchase_request import create_purchase_request
    with pytest.raises(Exception):
        create_purchase_request(
            actor=actor,
            tenant=tenant,
            data={
                "title": "Bad Warehouse",
                "warehouse": other_warehouse,
                "lines": [
                    {
                        "product": product,
                        "product_sku": product.sku,
                        "product_name": product.name,
                        "unit_of_measure": "PCS",
                        "quantity": Decimal("1.0000"),
                        "estimated_unit_price": Decimal("1.0000"),
                        "position": 1,
                    }
                ],
            },
        )


def test_create_purchase_order_rejects_cross_tenant_supplier(actor, tenant, other_supplier, product):
    from decimal import Decimal
    from apps.procurement.services.purchase_order import create_purchase_order
    with pytest.raises(Exception):
        create_purchase_order(
            actor=actor,
            tenant=tenant,
            data={
                "supplier": other_supplier,
                "lines": [
                    {
                        "product": product,
                        "product_sku": product.sku,
                        "product_name": product.name,
                        "unit_of_measure": "PCS",
                        "quantity": Decimal("1.0000"),
                        "unit_price": Decimal("1.0000"),
                        "position": 1,
                    }
                ],
            },
        )