// frontend/src/hooks/suppliers/useSupplierLookup.ts

import { useCallback } from "react";
import { useAppDispatch, useAppSelector } from "@/store/hooks";
import {
    fetchLookup, searchSuppliersLookup, fetchLookupSupplierSummary, resetLookupState,
    selectLookupItems, selectLookupSearchResults, selectLookupCachedSummaries,
    selectLookupLoading, selectLookupError
} from "@/store/suppliers";

export const useSupplierLookup = (tenantSlug: string) => {
    const dispatch = useAppDispatch();
    const items = useAppSelector(selectLookupItems);
    const searchResults = useAppSelector(selectLookupSearchResults);
    const cachedSummaries = useAppSelector(selectLookupCachedSummaries);
    const loading = useAppSelector(selectLookupLoading);
    const error = useAppSelector(selectLookupError);

    const lookup = useCallback((term?: string, limit = 25, signal?: AbortSignal) => dispatch(fetchLookup({ tenantSlug, term, limit, signal })).unwrap(), [dispatch, tenantSlug]);
    const search = useCallback((term: string, limit = 25, signal?: AbortSignal) => dispatch(searchSuppliersLookup({ tenantSlug, term, limit, signal })).unwrap(), [dispatch, tenantSlug]);
    const getSummary = useCallback((id: number, signal?: AbortSignal) => dispatch(fetchLookupSupplierSummary({ tenantSlug, id, signal })).unwrap(), [dispatch, tenantSlug]);
    const reset = useCallback(() => { dispatch(resetLookupState()); }, [dispatch]);

    return { items, searchResults, cachedSummaries, loading, error, lookup, search, getSummary, reset };
};