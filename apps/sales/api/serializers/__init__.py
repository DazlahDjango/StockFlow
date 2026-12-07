# apps/sales/api/serializers/__init__.py

from apps.sales.api.serializers.sales_order import (
    SalesOrderListSerializer,
    SalesOrderDetailSerializer,
    SalesOrderCreateSerializer,
    SalesOrderUpdateSerializer,
    SalesOrderCancelSerializer,
    SalesOrderHoldSerializer,
    SalesOrderApprovalDecisionSerializer,
)
from apps.sales.api.serializers.sales_order_line import (
    SalesOrderLineListSerializer,
    SalesOrderLineDetailSerializer,
    SalesOrderLineCreateSerializer,
    SalesOrderLineUpdateSerializer,
    SalesOrderLineReorderSerializer,
)
from apps.sales.api.serializers.reservation import (
    ReservationListSerializer,
    ReservationDetailSerializer,
    ReservationCreateSerializer,
    ReservationReleaseSerializer,
)
from apps.sales.api.serializers.fulfilment import (
    FulfilmentListSerializer,
    FulfilmentDetailSerializer,
    FulfilmentPickSerializer,
    FulfilmentPackSerializer,
)
from apps.sales.api.serializers.dispatch import (
    DispatchListSerializer,
    DispatchDetailSerializer,
    DispatchCreateSerializer,
    DispatchFailSerializer,
    DispatchCancelSerializer,
)
from apps.sales.api.serializers.cancellation import (
    CancellationListSerializer,
    CancellationDetailSerializer,
    CancellationRequestSerializer,
    CancellationRejectSerializer,
)
from apps.sales.api.serializers.return_order import (
    ReturnOrderListSerializer,
    ReturnOrderDetailSerializer,
    ReturnOrderCreateSerializer,
    ReturnOrderDecisionSerializer,
)
from apps.sales.api.serializers.return_order_line import (
    ReturnOrderLineListSerializer,
    ReturnOrderLineDetailSerializer,
    ReturnOrderLineCreateSerializer,
    ReturnOrderLineDispositionSerializer,
)
from apps.sales.api.serializers.customer import (
    CustomerListSerializer,
    CustomerDetailSerializer,
    CustomerCreateSerializer,
    CustomerUpdateSerializer,
    CustomerBlacklistSerializer,
    CustomerStatusChangeSerializer,
)
from apps.sales.api.serializers.customer_contact import (
    CustomerContactListSerializer,
    CustomerContactDetailSerializer,
    CustomerContactCreateSerializer,
    CustomerContactUpdateSerializer,
)
from apps.sales.api.serializers.sales_policy import (
    SalesPolicyListSerializer,
    SalesPolicyDetailSerializer,
    SalesPolicyUpdateSerializer,
)
from apps.sales.api.serializers.sales_note import (
    SalesNoteListSerializer,
    SalesNoteDetailSerializer,
    SalesNoteCreateSerializer,
    SalesNoteUpdateSerializer,
)

__all__ = [
    "SalesOrderListSerializer",
    "SalesOrderDetailSerializer",
    "SalesOrderCreateSerializer",
    "SalesOrderUpdateSerializer",
    "SalesOrderCancelSerializer",
    "SalesOrderHoldSerializer",
    "SalesOrderApprovalDecisionSerializer",
    "SalesOrderLineListSerializer",
    "SalesOrderLineDetailSerializer",
    "SalesOrderLineCreateSerializer",
    "SalesOrderLineUpdateSerializer",
    "SalesOrderLineReorderSerializer",
    "ReservationListSerializer",
    "ReservationDetailSerializer",
    "ReservationCreateSerializer",
    "ReservationReleaseSerializer",
    "FulfilmentListSerializer",
    "FulfilmentDetailSerializer",
    "FulfilmentPickSerializer",
    "FulfilmentPackSerializer",
    "DispatchListSerializer",
    "DispatchDetailSerializer",
    "DispatchCreateSerializer",
    "DispatchFailSerializer",
    "DispatchCancelSerializer",
    "CancellationListSerializer",
    "CancellationDetailSerializer",
    "CancellationRequestSerializer",
    "CancellationRejectSerializer",
    "ReturnOrderListSerializer",
    "ReturnOrderDetailSerializer",
    "ReturnOrderCreateSerializer",
    "ReturnOrderDecisionSerializer",
    "ReturnOrderLineListSerializer",
    "ReturnOrderLineDetailSerializer",
    "ReturnOrderLineCreateSerializer",
    "ReturnOrderLineDispositionSerializer",
    "CustomerListSerializer",
    "CustomerDetailSerializer",
    "CustomerCreateSerializer",
    "CustomerUpdateSerializer",
    "CustomerBlacklistSerializer",
    "CustomerStatusChangeSerializer",
    "CustomerContactListSerializer",
    "CustomerContactDetailSerializer",
    "CustomerContactCreateSerializer",
    "CustomerContactUpdateSerializer",
    "SalesPolicyListSerializer",
    "SalesPolicyDetailSerializer",
    "SalesPolicyUpdateSerializer",
    "SalesNoteListSerializer",
    "SalesNoteDetailSerializer",
    "SalesNoteCreateSerializer",
    "SalesNoteUpdateSerializer",
]