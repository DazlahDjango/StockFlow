import { useEffect, useMemo } from "react";
import { useParams, useNavigate, Outlet } from "react-router-dom";
import { WarehouseContext } from "@/contexts/warehouse";
import { useWarehouse } from "@/hooks/warehouse/useWarehouses";
import { useTenantSlug } from "@/hooks/tenants";

interface WarehouseProviderProps {
    children?: React.ReactNode;
}

export const WarehouseProvider = ({ children }: WarehouseProviderProps) => {
    const slug = useTenantSlug();
    const { warehouseId } = useParams<{ warehouseId: string }>();
    const navigate = useNavigate();

    const { entity: warehouse, loading, error, fetch } = useWarehouse(slug ?? "", warehouseId);

    useEffect(() => {
        if (error) {
            const status = (error as any)?.status;
            if (status === 404) navigate("/404", { replace: true });
            if (status === 403) navigate("/403", { replace: true });
        }
    }, [error, navigate]);

    const contextValue = useMemo(() => ({
        warehouseId: warehouseId || null,
        slug: slug ?? "",
        warehouse,
        loading,
        error,
        refresh: fetch,
    }), [warehouseId, slug, warehouse, loading, error, fetch]);

    if (loading && !warehouse) {
        return <div className="sf-loading-screen">Loading Warehouse Context...</div>;
    }

    return (
        <WarehouseContext.Provider value={contextValue}>
            {children || <Outlet />}
        </WarehouseContext.Provider>
    );
};