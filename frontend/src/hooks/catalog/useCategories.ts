// frontend/src/hooks/catalog/useCategories.ts

import { useCallback, useEffect, useMemo } from "react";
import { useAppDispatch, useAppSelector } from "@/store/hooks";
import {
    fetchCategories,
    fetchCategoryDetail,
    fetchCategoryChildren,
    createCategory,
    updateCategory,
    deleteCategory,
    activateCategory,
    deactivateCategory,
    archiveCategory,
    restoreCategory,
    clearCategoryError,
    setCategorySelected,
    selectCategories,
    selectCategoryState,
} from "@/store/catalog";
import type { CategoryCreatePayload, CategoryFilters, CategoryUpdatePayload } from "@/types/catalog";

export const useCategories = (tenantSlug: string, filters?: CategoryFilters) => {
    const dispatch = useAppDispatch();
    const state = useAppSelector(selectCategoryState);
    const items = useAppSelector(selectCategories);

    useEffect(() => {
        if (!tenantSlug) return;
        const promise = dispatch(fetchCategories({ tenantSlug, filters }));
        return () => { promise.abort(); };
    }, [dispatch, tenantSlug, JSON.stringify(filters)]);

    const fetchList = useCallback((overrideFilters?: CategoryFilters) => {
        return dispatch(fetchCategories({ tenantSlug, filters: overrideFilters ?? filters }));
    }, [dispatch, tenantSlug, filters]);

    const fetchDetail = useCallback((id: string) => {
        return dispatch(fetchCategoryDetail({ tenantSlug, id }));
    }, [dispatch, tenantSlug]);

    const fetchChildren = useCallback((parentId: string) => {
        return dispatch(fetchCategoryChildren({ tenantSlug, id: parentId }));
    }, [dispatch, tenantSlug]);

    const create = useCallback((payload: CategoryCreatePayload) => {
        return dispatch(createCategory({ tenantSlug, payload })).unwrap();
    }, [dispatch, tenantSlug]);

    const update = useCallback((id: string, payload: CategoryUpdatePayload) => {
        return dispatch(updateCategory({ tenantSlug, id, payload })).unwrap();
    }, [dispatch, tenantSlug]);

    const remove = useCallback((id: string) => {
        return dispatch(deleteCategory({ tenantSlug, id })).unwrap();
    }, [dispatch, tenantSlug]);

    const activate = useCallback((id: string) => {
        return dispatch(activateCategory({ tenantSlug, id })).unwrap();
    }, [dispatch, tenantSlug]);

    const deactivate = useCallback((id: string) => {
        return dispatch(deactivateCategory({ tenantSlug, id })).unwrap();
    }, [dispatch, tenantSlug]);

    const archive = useCallback((id: string) => {
        return dispatch(archiveCategory({ tenantSlug, id })).unwrap();
    }, [dispatch, tenantSlug]);

    const restore = useCallback((id: string) => {
        return dispatch(restoreCategory({ tenantSlug, id })).unwrap();
    }, [dispatch, tenantSlug]);

    const clearError = useCallback(() => { dispatch(clearCategoryError()); }, [dispatch]);
    const select = useCallback((category: typeof items[0] | null) => { dispatch(setCategorySelected(category)); }, [dispatch]);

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
        fetchList, fetchDetail, fetchChildren, create, update, remove, activate, deactivate, archive, restore, clearError, select,
    }), [items, state, fetchList, fetchDetail, fetchChildren, create, update, remove, activate, deactivate, archive, restore, clearError, select]);
};