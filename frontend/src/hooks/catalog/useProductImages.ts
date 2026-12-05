// frontend/src/hooks/catalog/useProductImages.ts

import { useCallback, useEffect, useMemo } from "react";
import { useAppDispatch, useAppSelector } from "@/store/hooks";
import {
    fetchProductImages,
    createProductImage,
    updateProductImage,
    deleteProductImage,
    setPrimaryProductImage,
    clearProductImageError,
    setProductImageSelected,
    selectProductImages,
    selectProductImageState,
} from "@/store/catalog";
import type { ProductImageCreatePayload, ProductImageFilters, ProductImageUpdatePayload } from "@/types/catalog";

export const useProductImages = (tenantSlug: string, filters?: ProductImageFilters) => {
    const dispatch = useAppDispatch();
    const state = useAppSelector(selectProductImageState);
    const items = useAppSelector(selectProductImages);

    useEffect(() => {
        if (!tenantSlug) return;
        const promise = dispatch(fetchProductImages({ tenantSlug, filters }));
        return () => { promise.abort(); };
    }, [dispatch, tenantSlug, JSON.stringify(filters)]);

    const fetchList = useCallback((overrideFilters?: ProductImageFilters) => dispatch(fetchProductImages({ tenantSlug, filters: overrideFilters ?? filters })), [dispatch, tenantSlug, filters]);
    const create = useCallback((payload: ProductImageCreatePayload) => dispatch(createProductImage({ tenantSlug, payload })).unwrap(), [dispatch, tenantSlug]);
    const update = useCallback((id: string, payload: ProductImageUpdatePayload) => dispatch(updateProductImage({ tenantSlug, id, payload })).unwrap(), [dispatch, tenantSlug]);
    const remove = useCallback((id: string) => dispatch(deleteProductImage({ tenantSlug, id })).unwrap(), [dispatch, tenantSlug]);
    const setPrimary = useCallback((id: string) => dispatch(setPrimaryProductImage({ tenantSlug, id })).unwrap(), [dispatch, tenantSlug]);
    const clearError = useCallback(() => dispatch(clearProductImageError()), [dispatch]);
    const select = useCallback((item: typeof items[0] | null) => dispatch(setProductImageSelected(item)), [dispatch]);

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
        fetchList, create, update, remove, setPrimary, clearError, select,
    }), [items, state, fetchList, create, update, remove, setPrimary, clearError, select]);
};