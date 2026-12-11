// frontend/src/routes/sales.routes.tsx

import { Navigate, type RouteObject } from "react-router-dom";
import { SALES_ROUTES } from "@/constants/routes/sales";

import CustomersPage from "@/pages/sales/CustomersPage";
import CustomerDetailPage from "@/pages/sales/CustomerDetailPage";
import OrdersPage from "@/pages/sales/OrdersPage";
import OrderCreatePage from "@/pages/sales/OrderCreatePage";
import OrderDetailPage from "@/pages/sales/OrderDetailPage";
import AvailabilityPage from "@/pages/sales/AvailabilityPage";
import ReservationsPage from "@/pages/sales/ReservationsPage";
import FulfilmentsPage from "@/pages/sales/FulfilmentsPage";
import FulfilmentDetailPage from "@/pages/sales/FulfilmentDetailPage";
import DispatchesPage from "@/pages/sales/DispatchesPage";
import DispatchDetailPage from "@/pages/sales/DispatchDetailPage";
import ReturnsPage from "@/pages/sales/ReturnsPage";
import ReturnDetailPage from "@/pages/sales/ReturnDetailPage";
import PoliciesPage from "@/pages/sales/PoliciesPage";
import NotesPage from "@/pages/sales/NotesPage";
import ReportsPage from "@/pages/sales/ReportsPage";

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