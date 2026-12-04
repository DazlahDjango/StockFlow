import { useMemo } from "react";
import { useAppSelector } from "@/store/hooks";
import { selectWarehouseList } from "@/store/warehouse/selectors/warehouse.selectors";
import type { Warehouse } from "@/types/warehouse";

export const useWarehouseScope = (currentWarehouseId?: number | string) => {
    const warehouses = useAppSelector(selectWarehouseList) as Warehouse[];

    const isScoped = useMemo(() => {
        if (!currentWarehouseId || warehouses.length === 0) return true;
        return warehouses.some(w => String(w.id) === String(currentWarehouseId));
    }, [warehouses, currentWarehouseId]);

    return { isScoped, warehouses };
};