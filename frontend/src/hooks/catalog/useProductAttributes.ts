// frontend/src/hooks/catalog/useProductAttributes.ts

import { useCallback, useEffect, useMemo } from "react";
import { useAppDispatch, useAppSelector } from "@/store/hooks";
import {
    fetchProductAttributes,
    createProductAttribute,
    updateProductAttribute,
    deleteProductAttribute,
    activateProductAttribute,
    restoreProductAttribute,
    clearProductAttributeError,
    setProductAttributeSelected,
    selectProductAttributes,
    selectProductAttributeState,
} from "@/store/catalog";
import type { ProductAttributeCreatePayload, ProductAttributeFilters, ProductAttributeUpdatePayload } from "@/types/catalog";

export const useProductAttributes = (tenantSlug: string, filters?: ProductAttributeFilters) => {
    const dispatch = useAppDispatch();
    const state = useAppSelector(selectProductAttributeState);
    const items = useAppSelector(selectProductAttributes);

    useEffect(() => {
        if (!tenantSlug) return;
        const promise = dispatch(fetchProductAttributes({ tenantSlug, filters }));
        return () => { promise.abort(); };
    }, [dispatch, tenantSlug, JSON.stringify(filters)]);

    const fetchList = useCallback((overrideFilters?: ProductAttributeFilters) => dispatch(fetchProductAttributes({ tenantSlug, filters: overrideFilters ?? filters })), [dispatch, tenantSlug, filters]);
    const create = useCallback((payload: ProductAttributeCreatePayload) => dispatch(createProductAttribute({ tenantSlug, payload })).unwrap(), [dispatch, tenantSlug]);
    const update = useCallback((id: string, payload: ProductAttributeUpdatePayload) => dispatch(updateProductAttribute({ tenantSlug, id, payload })).unwrap(), [dispatch, tenantSlug]);
    const remove = useCallback((id: string) => dispatch(deleteProductAttribute({ tenantSlug, id })).unwrap(), [dispatch, tenantSlug]);
    const activate = useCallback((id: string) => dispatch(activateProductAttribute({ tenantSlug, id })).unwrap(), [dispatch, tenantSlug]);
    const restore = useCallback((id: string) => dispatch(restoreProductAttribute({ tenantSlug, id })).unwrap(), [dispatch, tenantSlug]);
    const clearError = useCallback(() => dispatch(clearProductAttributeError()), [dispatch]);
    const select = useCallback((item: typeof items[0] | null) => dispatch(setProductAttributeSelected(item)), [dispatch]);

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
        fetchList, create, update, remove, activate, restore, clearError, select,
    }), [items, state, fetchList, create, update, remove, activate, restore, clearError, select]);
};