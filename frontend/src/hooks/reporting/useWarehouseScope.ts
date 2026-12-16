// frontend/src/hooks/reporting/useWarehouseScope.ts

import { useCallback, useEffect, useMemo, useState } from "react";
import { REPORTING_STORAGE_KEYS } from "@/constants/api/reporting";

const readStoredWarehouses = (): number[] => {
    try {
        const raw = localStorage.getItem(REPORTING_STORAGE_KEYS.warehouseScope);
        if (!raw) return [];
        const parsed = JSON.parse(raw) as unknown;
        if (!Array.isArray(parsed)) return [];
        return parsed.map((v) => Number(v)).filter((n) => Number.isFinite(n) && n > 0);
    } catch {
        return [];
    }
};

const writeStoredWarehouses = (ids: number[]): void => {
    try {
        localStorage.setItem(REPORTING_STORAGE_KEYS.warehouseScope, JSON.stringify(ids));
    } catch {
        return;
    }
};

export interface UseWarehouseScopeResult {
    warehouseIds: number[];
    isAllLocations: boolean;
    warehouseHeader: string | undefined;
    setWarehouseIds: (ids: number[]) => void;
    addWarehouse: (id: number) => void;
    removeWarehouse: (id: number) => void;
    clearWarehouses: () => void;
}

export const useWarehouseScope = (initial: number[] = []): UseWarehouseScopeResult => {
    const [warehouseIds, setState] = useState<number[]>(() => (initial.length > 0 ? initial : readStoredWarehouses()));

    const persist = useCallback((ids: number[]) => {
        const deduped = Array.from(new Set(ids.filter((n) => Number.isFinite(n) && n > 0)));
        setState(deduped);
        writeStoredWarehouses(deduped);
    }, []);

    const setWarehouseIds = useCallback((ids: number[]) => persist(ids), [persist]);

    const addWarehouse = useCallback((id: number) => persist([...warehouseIds, id]), [persist, warehouseIds]);

    const removeWarehouse = useCallback(
        (id: number) => persist(warehouseIds.filter((w) => w !== id)),
        [persist, warehouseIds]
    );

    const clearWarehouses = useCallback(() => persist([]), [persist]);

    useEffect(() => {
        if (initial.length > 0 && warehouseIds.length === 0) persist(initial);
    }, [initial, warehouseIds, persist]);

    const isAllLocations = warehouseIds.length === 0;

    const warehouseHeader = useMemo(
        () => (warehouseIds.length > 0 ? warehouseIds.join(",") : undefined),
        [warehouseIds]
    );

    return { warehouseIds, isAllLocations, warehouseHeader, setWarehouseIds, addWarehouse, removeWarehouse, clearWarehouses };
};