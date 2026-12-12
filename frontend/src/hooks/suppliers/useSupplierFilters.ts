// frontend/src/hooks/suppliers/useSupplierFilters.ts

import { useCallback } from "react";
import { useAppDispatch, useAppSelector } from "@/store/hooks";
import { setSupplierFilters, selectSupplierFilters } from "@/store/suppliers";
import type { SupplierFilters } from "@/types/suppliers";

export const useSupplierFilters = () => {
    const dispatch = useAppDispatch();
    const filters = useAppSelector(selectSupplierFilters);

    const update = useCallback((newFilters: SupplierFilters) => {
        dispatch(setSupplierFilters(newFilters as Record<string, unknown>));
    }, [dispatch]);

    const reset = useCallback(() => {
        dispatch(setSupplierFilters({}));
    }, [dispatch]);

    return { filters, update, reset };
};