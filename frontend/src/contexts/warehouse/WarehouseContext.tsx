import { createContext, useContext } from "react";
import type { Warehouse } from "@/types/warehouse";

export interface WarehouseContextValue {
    warehouseId: number | string | null;
    slug: string;
    warehouse: Warehouse | null;
    loading: boolean;
    error: unknown | null;
    refresh: () => void;
}

export const WarehouseContext = createContext<WarehouseContextValue | undefined>(undefined);

export const useWarehouseContext = (): WarehouseContextValue => {
    const context = useContext(WarehouseContext);
    if (context === undefined) {
        throw new Error("useWarehouseContext must be used within a WarehouseProvider");
    }
    return context;
};