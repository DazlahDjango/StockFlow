// frontend/src/hooks/suppliers/useSupplierCategories.ts

import { useCallback, useEffect } from "react";
import { useAppDispatch, useAppSelector } from "@/store/hooks";
import {
    fetchCategories, fetchCategoryTree, fetchCategoryDetail, createCategory, updateCategory,
    deleteCategory, restoreCategory, moveCategory, resetCategoryState,
    selectCategoryItems, selectCategoryTree, selectCategoryDetail, selectCategoryLoading, selectCategoryError
} from "@/store/suppliers";
import type { SupplierCategoryCreatePayload, SupplierCategoryUpdatePayload, SupplierCategoryMovePayload } from "@/types/suppliers";

export const useSupplierCategories = (tenantSlug: string) => {
    const dispatch = useAppDispatch();
    const items = useAppSelector(selectCategoryItems);
    const tree = useAppSelector(selectCategoryTree);
    const detail = useAppSelector(selectCategoryDetail);
    const loading = useAppSelector(selectCategoryLoading);
    const error = useAppSelector(selectCategoryError);

    useEffect(() => {
        dispatch(fetchCategories({ tenantSlug }));
        dispatch(fetchCategoryTree({ tenantSlug }));
        return () => { dispatch(resetCategoryState()); };
    }, [dispatch, tenantSlug]);

    const get = useCallback((id: number, signal?: AbortSignal) => dispatch(fetchCategoryDetail({ tenantSlug, id, signal })).unwrap(), [dispatch, tenantSlug]);
    const create = useCallback((payload: SupplierCategoryCreatePayload) => dispatch(createCategory({ tenantSlug, payload })).unwrap(), [dispatch, tenantSlug]);
    const update = useCallback((id: number, payload: SupplierCategoryUpdatePayload) => dispatch(updateCategory({ tenantSlug, id, payload })).unwrap(), [dispatch, tenantSlug]);
    const remove = useCallback((id: number) => dispatch(deleteCategory({ tenantSlug, id })).unwrap(), [dispatch, tenantSlug]);
    const restore = useCallback((id: number) => dispatch(restoreCategory({ tenantSlug, id })).unwrap(), [dispatch, tenantSlug]);
    const move = useCallback((id: number, payload: SupplierCategoryMovePayload) => dispatch(moveCategory({ tenantSlug, id, payload })).unwrap(), [dispatch, tenantSlug]);
    const refreshTree = useCallback(() => dispatch(fetchCategoryTree({ tenantSlug })).unwrap(), [dispatch, tenantSlug]);

    return { items, tree, detail, loading, error, get, create, update, remove, restore, move, refreshTree };
};