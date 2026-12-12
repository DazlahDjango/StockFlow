// frontend/src/hooks/suppliers/useSupplierDetail.ts

import { useCallback, useEffect } from "react";
import { useAppDispatch, useAppSelector } from "@/store/hooks";
import {
    fetchSupplierDetail, fetchSupplierSummary, activateSupplier, deactivateSupplier,
    blockSupplier, unblockSupplier, archiveSupplier, restoreSupplier, changeSupplierStatus,
    setPreferredSupplier, unsetPreferredSupplier, addSupplierCapability, removeSupplierCapability,
    addSupplierTag, removeSupplierTag, setSupplierMetadata, linkSupplierCategories, unlinkSupplierCategories,
    selectSupplierDetail, selectSupplierSummary, selectSupplierLoading, selectSupplierError
} from "@/store/suppliers";
import type { SupplierStatusUpdatePayload, SupplierBlockPayload, SupplierTagPayload, SupplierCapabilityPayload, SupplierMetadataPayload, SupplierCategoryLinkPayload } from "@/types/suppliers";

export const useSupplierDetail = (tenantSlug: string, id: number) => {
    const dispatch = useAppDispatch();
    const detail = useAppSelector(selectSupplierDetail);
    const summary = useAppSelector(selectSupplierSummary);
    const loading = useAppSelector(selectSupplierLoading);
    const error = useAppSelector(selectSupplierError);

    useEffect(() => {
        if (id) {
            dispatch(fetchSupplierDetail({ tenantSlug, id }));
            dispatch(fetchSupplierSummary({ tenantSlug, id }));
        }
    }, [dispatch, tenantSlug, id]);

    const activate = useCallback(() => dispatch(activateSupplier({ tenantSlug, id })).unwrap(), [dispatch, tenantSlug, id]);
    const deactivate = useCallback(() => dispatch(deactivateSupplier({ tenantSlug, id })).unwrap(), [dispatch, tenantSlug, id]);
    const block = useCallback((payload: SupplierBlockPayload) => dispatch(blockSupplier({ tenantSlug, id, payload })).unwrap(), [dispatch, tenantSlug, id]);
    const unblock = useCallback(() => dispatch(unblockSupplier({ tenantSlug, id })).unwrap(), [dispatch, tenantSlug, id]);
    const archive = useCallback(() => dispatch(archiveSupplier({ tenantSlug, id })).unwrap(), [dispatch, tenantSlug, id]);
    const restore = useCallback(() => dispatch(restoreSupplier({ tenantSlug, id })).unwrap(), [dispatch, tenantSlug, id]);
    const changeStatus = useCallback((payload: SupplierStatusUpdatePayload) => dispatch(changeSupplierStatus({ tenantSlug, id, payload })).unwrap(), [dispatch, tenantSlug, id]);
    const setPreferred = useCallback(() => dispatch(setPreferredSupplier({ tenantSlug, id })).unwrap(), [dispatch, tenantSlug, id]);
    const unsetPreferred = useCallback(() => dispatch(unsetPreferredSupplier({ tenantSlug, id })).unwrap(), [dispatch, tenantSlug, id]);
    const addCapability = useCallback((payload: SupplierCapabilityPayload) => dispatch(addSupplierCapability({ tenantSlug, id, payload })).unwrap(), [dispatch, tenantSlug, id]);
    const removeCapability = useCallback((payload: SupplierCapabilityPayload) => dispatch(removeSupplierCapability({ tenantSlug, id, payload })).unwrap(), [dispatch, tenantSlug, id]);
    const addTag = useCallback((payload: SupplierTagPayload) => dispatch(addSupplierTag({ tenantSlug, id, payload })).unwrap(), [dispatch, tenantSlug, id]);
    const removeTag = useCallback((payload: SupplierTagPayload) => dispatch(removeSupplierTag({ tenantSlug, id, payload })).unwrap(), [dispatch, tenantSlug, id]);
    const setMetadata = useCallback((payload: SupplierMetadataPayload) => dispatch(setSupplierMetadata({ tenantSlug, id, payload })).unwrap(), [dispatch, tenantSlug, id]);
    const linkCategories = useCallback((payload: SupplierCategoryLinkPayload) => dispatch(linkSupplierCategories({ tenantSlug, id, payload })).unwrap(), [dispatch, tenantSlug, id]);
    const unlinkCategories = useCallback((payload: SupplierCategoryLinkPayload) => dispatch(unlinkSupplierCategories({ tenantSlug, id, payload })).unwrap(), [dispatch, tenantSlug, id]);

    return {
        detail, summary, loading, error,
        activate, deactivate, block, unblock, archive, restore, changeStatus,
        setPreferred, unsetPreferred, addCapability, removeCapability,
        addTag, removeTag, setMetadata, linkCategories, unlinkCategories
    };
};