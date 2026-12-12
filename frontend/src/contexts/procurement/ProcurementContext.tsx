import { createContext } from "react";
import type { ApprovalListItem, GoodsReceiptListItem, PurchaseOrderListItem, PurchaseRequestListItem, Sequence, SupplierOrderReference } from "@/types/procurement";

export type ProcurementViewMode = "table" | "card";

export interface ProcurementContextValue {
    tenantSlug: string;
    viewMode: ProcurementViewMode;
    setViewMode: (mode: ProcurementViewMode) => void;
    activeWarehouseId: string | null;
    setActiveWarehouseId: (id: string | null) => void;
    activeSupplierId: string | null;
    setActiveSupplierId: (id: string | null) => void;
    isBootstrapped: boolean;
    openPurchaseRequests: PurchaseRequestListItem[];
    openPurchaseOrders: PurchaseOrderListItem[];
    openGoodsReceipts: GoodsReceiptListItem[];
    pendingApprovals: ApprovalListItem[];
    activeSequences: Sequence[];
    activeSupplierReferences: SupplierOrderReference[];
}

export const ProcurementContext = createContext<ProcurementContextValue | undefined>(undefined);