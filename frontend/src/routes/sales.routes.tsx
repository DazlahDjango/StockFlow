import { lazy } from "react";
import { Navigate, type RouteObject } from "react-router-dom";
import { SALES_ROUTES } from "@/constants/routes/sales";

const CustomersPage = lazy(() => import("@/pages/sales/CustomersPage"));
const CustomerDetailPage = lazy(() => import("@/pages/sales/CustomerDetailPage"));
const OrdersPage = lazy(() => import("@/pages/sales/OrdersPage"));
const OrderCreatePage = lazy(() => import("@/pages/sales/OrderCreatePage"));
const OrderDetailPage = lazy(() => import("@/pages/sales/OrderDetailPage"));
const AvailabilityPage = lazy(() => import("@/pages/sales/AvailabilityPage"));
const ReservationsPage = lazy(() => import("@/pages/sales/ReservationsPage"));
const FulfilmentsPage = lazy(() => import("@/pages/sales/FulfilmentsPage"));
const FulfilmentDetailPage = lazy(() => import("@/pages/sales/FulfilmentDetailPage"));
const DispatchesPage = lazy(() => import("@/pages/sales/DispatchesPage"));
const DispatchDetailPage = lazy(() => import("@/pages/sales/DispatchDetailPage"));
const ReturnsPage = lazy(() => import("@/pages/sales/ReturnsPage"));
const ReturnDetailPage = lazy(() => import("@/pages/sales/ReturnDetailPage"));
const PoliciesPage = lazy(() => import("@/pages/sales/PoliciesPage"));
const NotesPage = lazy(() => import("@/pages/sales/NotesPage"));
const ReportsPage = lazy(() => import("@/pages/sales/ReportsPage"));

export const salesRoutes: RouteObject[] = [
    {
        path: SALES_ROUTES.root,
        children: [
            { index: true, element: <Navigate to={SALES_ROUTES.orders} replace /> },
            { path: SALES_ROUTES.customers, element: <CustomersPage /> },
            { path: SALES_ROUTES.customerDetail, element: <CustomerDetailPage /> },
            { path: SALES_ROUTES.orders, element: <OrdersPage /> },
            { path: SALES_ROUTES.orderCreate, element: <OrderCreatePage /> },
            { path: SALES_ROUTES.orderDetail, element: <OrderDetailPage /> },
            { path: SALES_ROUTES.availability, element: <AvailabilityPage /> },
            { path: SALES_ROUTES.reservations, element: <ReservationsPage /> },
            { path: SALES_ROUTES.fulfilments, element: <FulfilmentsPage /> },
            { path: SALES_ROUTES.fulfilmentDetail, element: <FulfilmentDetailPage /> },
            { path: SALES_ROUTES.dispatches, element: <DispatchesPage /> },
            { path: SALES_ROUTES.dispatchDetail, element: <DispatchDetailPage /> },
            { path: SALES_ROUTES.returns, element: <ReturnsPage /> },
            { path: SALES_ROUTES.returnDetail, element: <ReturnDetailPage /> },
            { path: SALES_ROUTES.policies, element: <PoliciesPage /> },
            { path: SALES_ROUTES.notes, element: <NotesPage /> },
            { path: SALES_ROUTES.reports, element: <ReportsPage /> },
        ],
    },
];