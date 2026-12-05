// frontend/src/hooks/catalog/useProductVariants.ts

import { useCallback, useEffect, useMemo } from "react";
import { useAppDispatch, useAppSelector } from "@/store/hooks";
import {
    fetchProductVariants,
    createProductVariant,
    updateProductVariant,
    deleteProductVariant,
    activateProductVariant,
    deactivateProductVariant,
    archiveProductVariant,
    restoreProductVariant,
    clearProductVariantError,
    setProductVariantSelected,
    selectProductVariants,
    selectProductVariantState,
} from "@/store/catalog";
import type { ProductVariantCreatePayload, ProductVariantFilters, ProductVariantUpdatePayload } from "@/types/catalog";

export const useProductVariants = (tenantSlug: string, filters?: ProductVariantFilters) => {
    const dispatch = useAppDispatch();
    const state = useAppSelector(selectProductVariantState);
    const items = useAppSelector(selectProductVariants);

    useEffect(() => {
        if (!tenantSlug) return;
        const promise = dispatch(fetchProductVariants({ tenantSlug, filters }));
        return () => { promise.abort(); };
    }, [dispatch, tenantSlug, JSON.stringify(filters)]);

    const fetchList = useCallback((overrideFilters?: ProductVariantFilters) => dispatch(fetchProductVariants({ tenantSlug, filters: overrideFilters ?? filters })), [dispatch, tenantSlug, filters]);
    const create = useCallback((payload: ProductVariantCreatePayload) => dispatch(createProductVariant({ tenantSlug, payload })).unwrap(), [dispatch, tenantSlug]);
    const update = useCallback((id: string, payload: ProductVariantUpdatePayload) => dispatch(updateProductVariant({ tenantSlug, id, payload })).unwrap(), [dispatch, tenantSlug]);
    const remove = useCallback((id: string) => dispatch(deleteProductVariant({ tenantSlug, id })).unwrap(), [dispatch, tenantSlug]);
    const activate = useCallback((id: string) => dispatch(activateProductVariant({ tenantSlug, id })).unwrap(), [dispatch, tenantSlug]);
    const deactivate = useCallback((id: string) => dispatch(deactivateProductVariant({ tenantSlug, id })).unwrap(), [dispatch, tenantSlug]);
    const archive = useCallback((id: string) => dispatch(archiveProductVariant({ tenantSlug, id })).unwrap(), [dispatch, tenantSlug]);
    const restore = useCallback((id: string) => dispatch(restoreProductVariant({ tenantSlug, id })).unwrap(), [dispatch, tenantSlug]);
    const clearError = useCallback(() => dispatch(clearProductVariantError()), [dispatch]);
    const select = useCallback((item: typeof items[0] | null) => dispatch(setProductVariantSelected(item)), [dispatch]);

    return useMemo(() => ({
        items,
        selected: state.selected,
        loading: state.loading,
        creating: state.creating,
        updating: state.updating,
        deleting: state.deleting,
        actioning: state.actioning,
        error: state.error,
        pagination: { count: state.count, page: state.page, totalPages: state.totalPages, hasNext: state.next !== null, hasPrevious: state.previous !== null },
        fetchList, create, update, remove, activate, deactivate, archive, restore, clearError, select,
    }), [items, state, fetchList, create, update, remove, activate, deactivate, archive, restore, clearError, select]);
};