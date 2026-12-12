import { lazy } from "react";
import { type RouteObject } from "react-router-dom";
import { PROCUREMENT_ROUTES } from "@/constants/routes/procurement";

const ProcurementDashboardPage = lazy(() => import("@/pages/procurement/ProcurementDashboardPage"));
const PurchaseRequestsPage = lazy(() => import("@/pages/procurement/PurchaseRequestsPage"));
const PurchaseRequestCreatePage = lazy(() => import("@/pages/procurement/PurchaseRequestCreatePage"));
const PurchaseRequestDetailPage = lazy(() => import("@/pages/procurement/PurchaseRequestDetailPage"));
const PurchaseRequestEditPage = lazy(() => import("@/pages/procurement/PurchaseRequestEditPage"));
const PurchaseOrdersPage = lazy(() => import("@/pages/procurement/PurchaseOrdersPage"));
const PurchaseOrderCreatePage = lazy(() => import("@/pages/procurement/PurchaseOrderCreatePage"));
const PurchaseOrderDetailPage = lazy(() => import("@/pages/procurement/PurchaseOrderDetailPage"));
const PurchaseOrderEditPage = lazy(() => import("@/pages/procurement/PurchaseOrderEditPage"));
const GoodsReceiptsPage = lazy(() => import("@/pages/procurement/GoodsReceiptsPage"));
const GoodsReceiptCreatePage = lazy(() => import("@/pages/procurement/GoodsReceiptCreatePage"));
const GoodsReceiptDetailPage = lazy(() => import("@/pages/procurement/GoodsReceiptDetailPage"));
const GoodsReceiptEditPage = lazy(() => import("@/pages/procurement/GoodsReceiptEditPage"));
const ApprovalsPage = lazy(() => import("@/pages/procurement/ApprovalsPage"));
const ApprovalDetailPage = lazy(() => import("@/pages/procurement/ApprovalDetailPage"));
const SequencesPage = lazy(() => import("@/pages/procurement/SequencesPage"));
const SequenceCreatePage = lazy(() => import("@/pages/procurement/SequenceCreatePage"));
const SequenceDetailPage = lazy(() => import("@/pages/procurement/SequenceDetailPage"));
const SequenceEditPage = lazy(() => import("@/pages/procurement/SequenceEditPage"));
const SupplierReferencesPage = lazy(() => import("@/pages/procurement/SupplierReferencesPage"));
const SupplierReferenceCreatePage = lazy(() => import("@/pages/procurement/SupplierReferenceCreatePage"));
const SupplierReferenceDetailPage = lazy(() => import("@/pages/procurement/SupplierReferenceDetailPage"));
const SupplierReferenceEditPage = lazy(() => import("@/pages/procurement/SupplierReferenceEditPage"));

export const procurementRoutes: RouteObject[] = [
    {
        path: PROCUREMENT_ROUTES.root,
        children: [
            { index: true, element: <ProcurementDashboardPage /> },
            { path: PROCUREMENT_ROUTES.requests, element: <PurchaseRequestsPage /> },
            { path: PROCUREMENT_ROUTES.requestCreate, element: <PurchaseRequestCreatePage /> },
            { path: PROCUREMENT_ROUTES.requestDetail, element: <PurchaseRequestDetailPage /> },
            { path: PROCUREMENT_ROUTES.requestEdit, element: <PurchaseRequestEditPage /> },
            { path: PROCUREMENT_ROUTES.orders, element: <PurchaseOrdersPage /> },
            { path: PROCUREMENT_ROUTES.orderCreate, element: <PurchaseOrderCreatePage /> },
            { path: PROCUREMENT_ROUTES.orderDetail, element: <PurchaseOrderDetailPage /> },
            { path: PROCUREMENT_ROUTES.orderEdit, element: <PurchaseOrderEditPage /> },
            { path: PROCUREMENT_ROUTES.receipts, element: <GoodsReceiptsPage /> },
            { path: PROCUREMENT_ROUTES.receiptCreate, element: <GoodsReceiptCreatePage /> },
            { path: PROCUREMENT_ROUTES.receiptDetail, element: <GoodsReceiptDetailPage /> },
            { path: PROCUREMENT_ROUTES.receiptEdit, element: <GoodsReceiptEditPage /> },
            { path: PROCUREMENT_ROUTES.approvals, element: <ApprovalsPage /> },
            { path: PROCUREMENT_ROUTES.approvalDetail, element: <ApprovalDetailPage /> },
            { path: PROCUREMENT_ROUTES.sequences, element: <SequencesPage /> },
            { path: PROCUREMENT_ROUTES.sequenceCreate, element: <SequenceCreatePage /> },
            { path: PROCUREMENT_ROUTES.sequenceDetail, element: <SequenceDetailPage /> },
            { path: PROCUREMENT_ROUTES.sequenceEdit, element: <SequenceEditPage /> },
            { path: PROCUREMENT_ROUTES.supplierReferences, element: <SupplierReferencesPage /> },
            { path: PROCUREMENT_ROUTES.supplierReferenceCreate, element: <SupplierReferenceCreatePage /> },
            { path: PROCUREMENT_ROUTES.supplierReferenceDetail, element: <SupplierReferenceDetailPage /> },
            { path: PROCUREMENT_ROUTES.supplierReferenceEdit, element: <SupplierReferenceEditPage /> },
        ],
    },
];