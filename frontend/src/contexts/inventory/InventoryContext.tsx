import { createContext } from "react";
import type { StockBalance, StockMovementReason, AvailabilitySnapshot } from "@/types/inventory";

export type InventoryViewMode = "table" | "card";

export interface InventoryContextType {
    tenantSlug: string;
    viewMode: InventoryViewMode;
    setViewMode: (mode: InventoryViewMode) => void;
    activeWarehouseId: string | null;
    setActiveWarehouseId: (id: string | null) => void;
    isBootstrapped: boolean;
    activeReasons: StockMovementReason[];
    lowStockBalances: StockBalance[];
    availability: AvailabilitySnapshot | null;
}

export const InventoryContext = createContext<InventoryContextType | undefined>(undefined);