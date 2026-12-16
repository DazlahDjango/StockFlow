// frontend/src/hooks/reporting/useReportingFilters.ts

import { useCallback, useMemo, useState } from "react";
import type { MovementHistoryParams, SupplierPerformanceParams } from "@/types/reporting";

export interface MovementFilters extends MovementHistoryParams {
    product_id?: number;
    warehouse_id?: number;
    movement_type?: string;
    direction?: string;
    reference_type?: string;
    reason_id?: number;
    days?: number;
}

export interface UseMovementFiltersResult {
    filters: MovementFilters;
    setFilter: <K extends keyof MovementFilters>(key: K, value: MovementFilters[K]) => void;
    setFilters: (next: MovementFilters) => void;
    clearFilters: () => void;
    activeCount: number;
}

export const useMovementFilters = (initial: MovementFilters = {}): UseMovementFiltersResult => {
    const [filters, setFiltersState] = useState<MovementFilters>(initial);

    const setFilter = useCallback(<K extends keyof MovementFilters>(key: K, value: MovementFilters[K]) => {
        setFiltersState((prev) => ({ ...prev, [key]: value }));
    }, []);

    const setFilters = useCallback((next: MovementFilters) => setFiltersState(next), []);

    const clearFilters = useCallback(() => setFiltersState(initial), [initial]);

    const activeCount = useMemo(() => {
        return Object.values(filters).filter((v) => v !== undefined && v !== null && v !== "").length;
    }, [filters]);

    return { filters, setFilter, setFilters, clearFilters, activeCount };
};

export interface UseSupplierPerformanceFiltersResult {
    filters: SupplierPerformanceParams;
    setFilter: <K extends keyof SupplierPerformanceParams>(key: K, value: SupplierPerformanceParams[K]) => void;
    setFilters: (next: SupplierPerformanceParams) => void;
    clearFilters: () => void;
    activeCount: number;
}

export const useSupplierPerformanceFilters = (initial: SupplierPerformanceParams = {}): UseSupplierPerformanceFiltersResult => {
    const [filters, setFiltersState] = useState<SupplierPerformanceParams>(initial);

    const setFilter = useCallback(<K extends keyof SupplierPerformanceParams>(key: K, value: SupplierPerformanceParams[K]) => {
        setFiltersState((prev) => ({ ...prev, [key]: value }));
    }, []);

    const setFilters = useCallback((next: SupplierPerformanceParams) => setFiltersState(next), []);

    const clearFilters = useCallback(() => setFiltersState(initial), [initial]);

    const activeCount = useMemo(() => Object.values(filters).filter((v) => v !== undefined && v !== null).length, [filters]);

    return { filters, setFilter, setFilters, clearFilters, activeCount };
};