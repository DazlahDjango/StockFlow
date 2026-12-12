import { useCallback, useEffect, useMemo, useState, type ReactNode } from "react";
import { useAppSelector } from "@/store/hooks";
import { useTenantSlug } from "@/hooks/tenants";
import { useApprovals, useGoodsReceipts, usePurchaseOrders, usePurchaseRequests, useSequences, useSupplierOrderReferences } from "@/hooks/procurement";
import {
    selectActiveSequences,
    selectActiveSupplierReferences,
    selectApprovalListCount,
    selectGoodsReceiptListCount,
    selectPendingApprovals,
    selectPurchaseOrderListCount,
    selectPurchaseRequestCount,
    selectSequenceListCount,
    selectSupplierReferenceListCount,
} from "@/store/procurement";
import { ProcurementContext, type ProcurementViewMode } from "@/contexts/procurement";
import { PROCUREMENT_STORAGE_KEYS } from "@/constants/custom/procurement";

interface ProcurementProviderProps {
    children: ReactNode;
}

export const ProcurementProvider = ({ children }: ProcurementProviderProps) => {
    const tenantSlug = useTenantSlug();

    const [viewMode, setViewModeState] = useState<ProcurementViewMode>(() => {
        if (typeof window === "undefined") {
            return "table";
        }
        const stored = window.localStorage.getItem(PROCUREMENT_STORAGE_KEYS.viewMode);
        return stored === "card" ? "card" : "table";
    });

    const [activeWarehouseId, setActiveWarehouseIdState] = useState<string | null>(() => {
        if (typeof window === "undefined") {
            return null;
        }
        return window.localStorage.getItem(PROCUREMENT_STORAGE_KEYS.activeWarehouseId);
    });

    const [activeSupplierId, setActiveSupplierIdState] = useState<string | null>(() => {
        if (typeof window === "undefined") {
            return null;
        }
        return window.localStorage.getItem(PROCUREMENT_STORAGE_KEYS.activeSupplierId);
    });

    const { items: purchaseRequests, fetchList: fetchPurchaseRequests } = usePurchaseRequests();
    const { items: purchaseOrders, fetchList: fetchPurchaseOrders } = usePurchaseOrders();
    const { items: goodsReceipts, fetchList: fetchGoodsReceipts } = useGoodsReceipts();
    const { items: _approvals, fetchList: fetchApprovals } = useApprovals();
    const { items: _sequences, fetchList: fetchSequences } = useSequences();
    const { items: _supplierReferences, fetchList: fetchSupplierReferences } = useSupplierOrderReferences();

    const pendingApprovals = useAppSelector(selectPendingApprovals);
    const activeSequences = useAppSelector(selectActiveSequences);
    const activeSupplierReferences = useAppSelector(selectActiveSupplierReferences);

    const purchaseRequestCount = useAppSelector(selectPurchaseRequestCount);
    const purchaseOrderCount = useAppSelector(selectPurchaseOrderListCount);
    const goodsReceiptCount = useAppSelector(selectGoodsReceiptListCount);
    const approvalCount = useAppSelector(selectApprovalListCount);
    const sequenceCount = useAppSelector(selectSequenceListCount);
    const supplierReferenceCount = useAppSelector(selectSupplierReferenceListCount);

    const isBootstrapped = purchaseRequestCount >= 0 && purchaseOrderCount >= 0 && goodsReceiptCount >= 0 && approvalCount >= 0 && sequenceCount >= 0 && supplierReferenceCount >= 0;

    useEffect(() => {
        if (!tenantSlug) {
            return;
        }
        fetchPurchaseRequests(tenantSlug).catch(() => undefined);
        fetchPurchaseOrders(tenantSlug).catch(() => undefined);
        fetchGoodsReceipts(tenantSlug).catch(() => undefined);
        fetchApprovals(tenantSlug).catch(() => undefined);
        fetchSequences(tenantSlug).catch(() => undefined);
        fetchSupplierReferences(tenantSlug).catch(() => undefined);
    }, [tenantSlug, fetchPurchaseRequests, fetchPurchaseOrders, fetchGoodsReceipts, fetchApprovals, fetchSequences, fetchSupplierReferences]);

    const setViewMode = useCallback((mode: ProcurementViewMode) => {
        setViewModeState(mode);
        if (typeof window !== "undefined") {
            window.localStorage.setItem(PROCUREMENT_STORAGE_KEYS.viewMode, mode);
        }
    }, []);

    const setActiveWarehouseId = useCallback((id: string | null) => {
        setActiveWarehouseIdState(id);
        if (typeof window !== "undefined") {
            if (id) {
                window.localStorage.setItem(PROCUREMENT_STORAGE_KEYS.activeWarehouseId, id);
            } else {
                window.localStorage.removeItem(PROCUREMENT_STORAGE_KEYS.activeWarehouseId);
            }
        }
    }, []);

    const setActiveSupplierId = useCallback((id: string | null) => {
        setActiveSupplierIdState(id);
        if (typeof window !== "undefined") {
            if (id) {
                window.localStorage.setItem(PROCUREMENT_STORAGE_KEYS.activeSupplierId, id);
            } else {
                window.localStorage.removeItem(PROCUREMENT_STORAGE_KEYS.activeSupplierId);
            }
        }
    }, []);

    const value = useMemo(() => ({
        tenantSlug: tenantSlug ?? "",
        viewMode,
        setViewMode,
        activeWarehouseId,
        setActiveWarehouseId,
        activeSupplierId,
        setActiveSupplierId,
        isBootstrapped,
        openPurchaseRequests: purchaseRequests,
        openPurchaseOrders: purchaseOrders,
        openGoodsReceipts: goodsReceipts,
        pendingApprovals,
        activeSequences,
        activeSupplierReferences,
    }), [tenantSlug, viewMode, setViewMode, activeWarehouseId, setActiveWarehouseId, activeSupplierId, setActiveSupplierId, isBootstrapped, purchaseRequests, purchaseOrders, goodsReceipts, pendingApprovals, activeSequences, activeSupplierReferences]);

    return (
        <ProcurementContext.Provider value={value}>
            {children}
        </ProcurementContext.Provider>
    );
};