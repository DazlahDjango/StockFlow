// frontend/src/hooks/catalog/useProducts.ts

import { useCallback, useEffect, useMemo } from "react";
import { useAppDispatch, useAppSelector } from "@/store/hooks";
import {
    fetchProducts,
    createProduct,
    updateProduct,
    deleteProduct,
    activateProduct,
    deactivateProduct,
    publishProduct,
    discontinueProduct,
    archiveProduct,
    archiveProductCascade,
    restoreProduct,
    clearProductError,
    setProductSelected,
    selectProducts,
    selectProductState,
} from "@/store/catalog";
import type { ProductCreatePayload, ProductFilters, ProductUpdatePayload } from "@/types/catalog";

export const useProducts = (tenantSlug: string, filters?: ProductFilters) => {
    const dispatch = useAppDispatch();
    const state = useAppSelector(selectProductState);
    const items = useAppSelector(selectProducts);

    useEffect(() => {
        if (!tenantSlug) return;
        const promise = dispatch(fetchProducts({ tenantSlug, filters }));
        return () => { promise.abort(); };
    }, [dispatch, tenantSlug, JSON.stringify(filters)]);

    const fetchList = useCallback((overrideFilters?: ProductFilters) => dispatch(fetchProducts({ tenantSlug, filters: overrideFilters ?? filters })), [dispatch, tenantSlug, filters]);
    const create = useCallback((payload: ProductCreatePayload) => dispatch(createProduct({ tenantSlug, payload })).unwrap(), [dispatch, tenantSlug]);
    const update = useCallback((id: string, payload: ProductUpdatePayload) => dispatch(updateProduct({ tenantSlug, id, payload })).unwrap(), [dispatch, tenantSlug]);
    const remove = useCallback((id: string) => dispatch(deleteProduct({ tenantSlug, id })).unwrap(), [dispatch, tenantSlug]);
    const activate = useCallback((id: string) => dispatch(activateProduct({ tenantSlug, id })).unwrap(), [dispatch, tenantSlug]);
    const deactivate = useCallback((id: string) => dispatch(deactivateProduct({ tenantSlug, id })).unwrap(), [dispatch, tenantSlug]);
    const publish = useCallback((id: string) => dispatch(publishProduct({ tenantSlug, id })).unwrap(), [dispatch, tenantSlug]);
    const discontinue = useCallback((id: string) => dispatch(discontinueProduct({ tenantSlug, id })).unwrap(), [dispatch, tenantSlug]);
    const archive = useCallback((id: string) => dispatch(archiveProduct({ tenantSlug, id })).unwrap(), [dispatch, tenantSlug]);
    const archiveCascade = useCallback((id: string) => dispatch(archiveProductCascade({ tenantSlug, id })).unwrap(), [dispatch, tenantSlug]);
    const restore = useCallback((id: string) => dispatch(restoreProduct({ tenantSlug, id })).unwrap(), [dispatch, tenantSlug]);
    const clearError = useCallback(() => dispatch(clearProductError()), [dispatch]);
    const select = useCallback((item: typeof items[0] | null) => dispatch(setProductSelected(item)), [dispatch]);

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
        fetchList, create, update, remove, activate, deactivate, publish, discontinue, archive, archiveCascade, restore, clearError, select,
    }), [items, state, fetchList, create, update, remove, activate, deactivate, publish, discontinue, archive, archiveCascade, restore, clearError, select]);
};