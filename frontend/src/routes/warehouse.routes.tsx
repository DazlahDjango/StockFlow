import { lazy } from "react";
import { Navigate, type RouteObject } from "react-router-dom";
import { WarehouseProvider } from "@/providers/warehouse/WarehouseProvider";
import { WarehouseScopeGuard } from "@/components/warehouse/common";

const WarehousesPage = lazy(() => import("@/pages/warehouse/WarehousesPage"));
const WarehouseDetailPage = lazy(() => import("@/pages/warehouse/WarehouseDetailPage"));
const DashboardPage = lazy(() => import("@/pages/warehouse/DashboardPage"));
const LocationTreePage = lazy(() => import("@/pages/warehouse/LocationTreePage"));
const AssignmentsPage = lazy(() => import("@/pages/warehouse/AssignmentsPage"));
const CapacitiesPage = lazy(() => import("@/pages/warehouse/CapacitiesPage"));
const WarehouseSettingsPage = lazy(() => import("@/pages/warehouse/WarehouseSettingsPage"));

export const warehouseRoutes: RouteObject[] = [
    {
        path: "warehouse",
        children: [
            { index: true, element: <Navigate to="warehouses" replace /> },
            { path: "warehouses", element: <WarehousesPage /> },
            {
                path: "warehouses/:warehouseId",
                element: <WarehouseProvider />,
                children: [
                    {
                        element: <WarehouseScopeGuard />,
                        children: [
                            { index: true, element: <Navigate to="dashboard" replace /> },
                            {
                                path: "dashboard",
                                element: <WarehouseDetailPage />,
                                children: [{ index: true, element: <DashboardPage /> }]
                            },
                            { path: "locations", element: <LocationTreePage /> },
                            { path: "assignments", element: <AssignmentsPage /> },
                            { path: "capacities", element: <CapacitiesPage /> },
                            { path: "settings", element: <WarehouseSettingsPage /> },
                        ]
                    }
                ]
            }
        ]
    }
];