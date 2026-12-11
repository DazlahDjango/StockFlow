// frontend/src/hooks/sales/useAvailability.ts

import { useCallback, useMemo } from "react";
import { useAppDispatch, useAppSelector } from "@/store/hooks";
import {
    fetchAvailabilitySnapshot,
    fetchWarehouseAvailability,
    fetchBulkAvailability,
    checkAvailability,
    fetchInventorySnapshot,
    selectAvailabilitySnapshot,
    selectWarehouseAvailability,
    selectAvailabilityBulk,
    selectAvailabilityCheck,
    selectInventorySnapshot,
} from "@/store/sales";
import type {
    AvailabilityBulkRequest,
    AvailabilityBulkResponse,
    AvailabilityCheckRequest,
    AvailabilityCheckResponse,
    AvailabilitySnapshot,
    InventorySnapshot,
    WarehouseAvailability,
} from "@/types/sales";

export interface UseAvailabilityResult {
    snapshot: AvailabilitySnapshot | null;
    warehouse: WarehouseAvailability | null;
    bulk: AvailabilityBulkResponse | null;
    check: AvailabilityCheckResponse | null;
    inventory: InventorySnapshot | null;
    loadProduct: (productId: string, warehouseId?: string) => Promise<AvailabilitySnapshot>;
    loadWarehouse: (warehouseId: string) => Promise<WarehouseAvailability>;
    loadBulk: (payload: AvailabilityBulkRequest) => Promise<AvailabilityBulkResponse>;
    runCheck: (payload: AvailabilityCheckRequest) => Promise<AvailabilityCheckResponse>;
    loadInventory: (productId: string, warehouseId?: string) => Promise<InventorySnapshot>;
}

export const useAvailability = (tenantSlug: string): UseAvailabilityResult => {
    const dispatch = useAppDispatch();
    const snapshot = useAppSelector(selectAvailabilitySnapshot);
    const warehouse = useAppSelector(selectWarehouseAvailability);
    const bulk = useAppSelector(selectAvailabilityBulk);
    const check = useAppSelector(selectAvailabilityCheck);
    const inventory = useAppSelector(selectInventorySnapshot);

    const loadProduct = useCallback(async (productId: string, warehouseId?: string) => dispatch(fetchAvailabilitySnapshot({ tenantSlug, productId, warehouseId })).unwrap(), [dispatch, tenantSlug]);
    const loadWarehouse = useCallback(async (warehouseId: string) => dispatch(fetchWarehouseAvailability({ tenantSlug, warehouseId })).unwrap(), [dispatch, tenantSlug]);
    const loadBulk = useCallback(async (payload: AvailabilityBulkRequest) => dispatch(fetchBulkAvailability({ tenantSlug, payload })).unwrap(), [dispatch, tenantSlug]);
    const runCheck = useCallback(async (payload: AvailabilityCheckRequest) => dispatch(checkAvailability({ tenantSlug, payload })).unwrap(), [dispatch, tenantSlug]);
    const loadInventory = useCallback(async (productId: string, warehouseId?: string) => dispatch(fetchInventorySnapshot({ tenantSlug, productId, warehouseId })).unwrap(), [dispatch, tenantSlug]);

    return useMemo(() => ({ snapshot, warehouse, bulk, check, inventory, loadProduct, loadWarehouse, loadBulk, runCheck, loadInventory }), [snapshot, warehouse, bulk, check, inventory, loadProduct, loadWarehouse, loadBulk, runCheck, loadInventory]);
};