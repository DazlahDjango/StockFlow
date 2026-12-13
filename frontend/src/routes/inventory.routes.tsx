import { lazy } from "react";
import { type RouteObject } from "react-router-dom";
import { INVENTORY_ROUTES } from "@/constants/routes/inventory";

const InventoryDashboardPage = lazy(() => import("@/pages/inventory/InventoryDashboardPage"));
const ReasonsPage = lazy(() => import("@/pages/inventory/ReasonsPage"));
const MovementsPage = lazy(() => import("@/pages/inventory/MovementsPage"));
const BalancesPage = lazy(() => import("@/pages/inventory/BalancesPage"));
const ReservationsPage = lazy(() => import("@/pages/inventory/ReservationsPage"));
const TransfersPage = lazy(() => import("@/pages/inventory/TransfersPage"));
const AdjustmentsPage = lazy(() => import("@/pages/inventory/AdjustmentsPage"));
const CountsPage = lazy(() => import("@/pages/inventory/CountsPage"));
const ReconciliationPage = lazy(() => import("@/pages/inventory/ReconciliationPage"));

export const inventoryRoutes: RouteObject[] = [
    {
        path: INVENTORY_ROUTES.root,
        children: [
            { index: true, element: <InventoryDashboardPage /> },
            { path: INVENTORY_ROUTES.reasons, element: <ReasonsPage /> },
            { path: INVENTORY_ROUTES.movements, element: <MovementsPage /> },
            { path: INVENTORY_ROUTES.balances, element: <BalancesPage /> },
            { path: INVENTORY_ROUTES.reservations, element: <ReservationsPage /> },
            { path: INVENTORY_ROUTES.transfers, element: <TransfersPage /> },
            { path: INVENTORY_ROUTES.adjustments, element: <AdjustmentsPage /> },
            { path: INVENTORY_ROUTES.counts, element: <CountsPage /> },
            { path: INVENTORY_ROUTES.reconciliation, element: <ReconciliationPage /> },
        ],
    },
];