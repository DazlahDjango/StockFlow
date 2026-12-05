// frontend/src/hooks/catalog/useProductDetail.ts

import { useCallback, useEffect, useMemo } from "react";
import { useAppDispatch, useAppSelector } from "@/store/hooks";
import {
    fetchProductDetail,
    fetchProductVariantsOfProduct,
    selectProductState,
    selectProductSelected,
    clearProductSelected,
    clearProductError,
    updateProduct,
    deleteProduct,
    publishProduct,
    discontinueProduct,
    archiveProduct,
    archiveProductCascade,
    restoreProduct,
    activateProduct,
    deactivateProduct,
} from "@/store/catalog";
import type { ProductUpdatePayload } from "@/types/catalog";

export const useProductDetail = (tenantSlug: string, productId: string | undefined) => {
    const dispatch = useAppDispatch();
    const state = useAppSelector(selectProductState);
    const product = useAppSelector(selectProductSelected);

    useEffect(() => {
        if (!tenantSlug || !productId) return;
        const promise = dispatch(fetchProductDetail({ tenantSlug, id: productId }));
        return () => { promise.abort(); dispatch(clearProductSelected()); };
    }, [dispatch, tenantSlug, productId]);

    const fetchVariants = useCallback(() => {
        if (!tenantSlug || !productId) return;
        return dispatch(fetchProductVariantsOfProduct({ tenantSlug, id: productId }));
    }, [dispatch, tenantSlug, productId]);

    const update = useCallback((payload: ProductUpdatePayload) => {
        if (!productId) return Promise.reject(new Error("No productId"));
        return dispatch(updateProduct({ tenantSlug, id: productId, payload })).unwrap();
    }, [dispatch, tenantSlug, productId]);

    const remove = useCallback(() => {
        if (!productId) return Promise.reject(new Error("No productId"));
        return dispatch(deleteProduct({ tenantSlug, id: productId })).unwrap();
    }, [dispatch, tenantSlug, productId]);

    const publish = useCallback(() => {
        if (!productId) return Promise.reject(new Error("No productId"));
        return dispatch(publishProduct({ tenantSlug, id: productId })).unwrap();
    }, [dispatch, tenantSlug, productId]);

    const discontinue = useCallback(() => {
        if (!productId) return Promise.reject(new Error("No productId"));
        return dispatch(discontinueProduct({ tenantSlug, id: productId })).unwrap();
    }, [dispatch, tenantSlug, productId]);

    const archive = useCallback(() => {
        if (!productId) return Promise.reject(new Error("No productId"));
        return dispatch(archiveProduct({ tenantSlug, id: productId })).unwrap();
    }, [dispatch, tenantSlug, productId]);

    const archiveCascade = useCallback(() => {
        if (!productId) return Promise.reject(new Error("No productId"));
        return dispatch(archiveProductCascade({ tenantSlug, id: productId })).unwrap();
    }, [dispatch, tenantSlug, productId]);

    const restore = useCallback(() => {
        if (!productId) return Promise.reject(new Error("No productId"));
        return dispatch(restoreProduct({ tenantSlug, id: productId })).unwrap();
    }, [dispatch, tenantSlug, productId]);

    const activate = useCallback(() => {
        if (!productId) return Promise.reject(new Error("No productId"));
        return dispatch(activateProduct({ tenantSlug, id: productId })).unwrap();
    }, [dispatch, tenantSlug, productId]);

    const deactivate = useCallback(() => {
        if (!productId) return Promise.reject(new Error("No productId"));
        return dispatch(deactivateProduct({ tenantSlug, id: productId })).unwrap();
    }, [dispatch, tenantSlug, productId]);

    const clearError = useCallback(() => dispatch(clearProductError()), [dispatch]);

    return useMemo(() => ({
        product,
        loading: state.loading,
        error: state.error,
        updating: state.updating,
        deleting: state.deleting,
        actioning: state.actioning,
        fetchVariants, update, remove, publish, discontinue, archive, archiveCascade, restore, activate, deactivate, clearError
    }), [product, state, fetchVariants, update, remove, publish, discontinue, archive, archiveCascade, restore, activate, deactivate, clearError]);
};