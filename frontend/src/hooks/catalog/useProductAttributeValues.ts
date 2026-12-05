import { useCallback, useEffect, useMemo } from "react";
import { useAppDispatch, useAppSelector } from "@/store/hooks";
import {
    fetchProductAttributeValues,
    createProductAttributeValue,
    updateProductAttributeValue,
    deleteProductAttributeValue,
    clearProductAttributeValueError,
    setProductAttributeValueSelected,
    selectProductAttributeValues,
    selectProductAttributeValueState,
} from "@/store/catalog";
import type { ProductAttributeValueCreatePayload, ProductAttributeValueFilters, ProductAttributeValueUpdatePayload } from "@/types/catalog";

export const useProductAttributeValues = (tenantSlug: string, filters?: ProductAttributeValueFilters) => {
    const dispatch = useAppDispatch();
    const state = useAppSelector(selectProductAttributeValueState);
    const items = useAppSelector(selectProductAttributeValues);

    useEffect(() => {
        if (!tenantSlug) return;
        const promise = dispatch(fetchProductAttributeValues({ tenantSlug, filters }));
        return () => { promise.abort(); };
    }, [dispatch, tenantSlug, JSON.stringify(filters)]);

    const fetchList = useCallback((overrideFilters?: ProductAttributeValueFilters) => dispatch(fetchProductAttributeValues({ tenantSlug, filters: overrideFilters ?? filters })), [dispatch, tenantSlug, filters]);
    const create = useCallback((payload: ProductAttributeValueCreatePayload) => dispatch(createProductAttributeValue({ tenantSlug, payload })).unwrap(), [dispatch, tenantSlug]);
    const update = useCallback((id: string, payload: ProductAttributeValueUpdatePayload) => dispatch(updateProductAttributeValue({ tenantSlug, id, payload })).unwrap(), [dispatch, tenantSlug]);
    const remove = useCallback((id: string) => dispatch(deleteProductAttributeValue({ tenantSlug, id })).unwrap(), [dispatch, tenantSlug]);
    const clearError = useCallback(() => dispatch(clearProductAttributeValueError()), [dispatch]);
    const select = useCallback((item: typeof items[0] | null) => dispatch(setProductAttributeValueSelected(item)), [dispatch]);

    return useMemo(() => ({
        items,
        selected: state.selected,
        loading: state.loading,
        creating: state.creating,
        updating: state.updating,
        deleting: state.deleting,
        error: state.error,
        pagination: { count: state.count, page: state.page, totalPages: state.totalPages, hasNext: state.next !== null, hasPrevious: state.previous !== null },
        fetchList, create, update, remove, clearError, select,
    }), [items, state, fetchList, create, update, remove, clearError, select]);
};