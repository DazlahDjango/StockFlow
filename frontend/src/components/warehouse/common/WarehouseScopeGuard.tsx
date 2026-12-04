import { Navigate, Outlet } from "react-router-dom";
import { useWarehouseScope } from "@/hooks/warehouse/useWarehouseScope";
import { useWarehouseContext } from "@/contexts/warehouse";

interface WarehouseScopeGuardProps {
    children?: React.ReactNode;
}

export const WarehouseScopeGuard = ({ children }: WarehouseScopeGuardProps) => {
    const { warehouseId } = useWarehouseContext();
    const { isScoped } = useWarehouseScope(warehouseId ?? undefined);

    if (!isScoped) {
        return <Navigate to="/403" replace />;
    }

    return <>{children || <Outlet />}</>;
};

export default WarehouseScopeGuard;