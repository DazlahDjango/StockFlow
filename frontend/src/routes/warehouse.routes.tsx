import { Navigate, type RouteObject } from "react-router-dom";
import { WarehouseProvider } from "@/providers/warehouse/WarehouseProvider";
import { WarehouseScopeGuard } from "@/components/warehouse/common";
import {
    WarehousesPage,
    WarehouseDetailPage,
    DashboardPage,
    LocationTreePage,
    AssignmentsPage,
    CapacitiesPage,
    WarehouseSettingsPage
} from "@/pages/warehouse";

export const warehouseRoutes: RouteObject[] = [
    {
        path: "warehouse",
        children: [
            // Global Warehouse List - Does not require an active warehouse context
            { index: true, element: <Navigate to="warehouses" replace /> },
            { path: "warehouses", element: <WarehousesPage /> },

            // Nested routes that require a specific Warehouse Context
            {
                path: "warehouses/:warehouseId",
                element: <WarehouseProvider />, // Provides the warehouse context
                children: [
                    {
                        element: <WarehouseScopeGuard />, // Ensures user has access
                        children: [
                            { index: true, element: <Navigate to="dashboard" replace /> },
                            {
                                path: "dashboard",
                                element: <WarehouseDetailPage />,
                                children: [
                                    { index: true, element: <DashboardPage /> }
                                ]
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