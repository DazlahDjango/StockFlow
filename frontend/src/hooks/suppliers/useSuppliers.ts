// frontend/src/hooks/suppliers/useSuppliers.ts

import { useCallback, useMemo } from "react";
import { useAppDispatch, useAppSelector } from "@/store/hooks";
import {
    fetchSuppliers, fetchSupplierDetail, fetchSupplierSummary, createSupplier, updateSupplier,
    deleteSupplier, softDeleteSupplier, bulkUpdateSuppliers, activateSupplier, deactivateSupplier,
    blockSupplier, unblockSupplier, archiveSupplier, restoreSupplier, changeSupplierStatus,
    setPreferredSupplier, unsetPreferredSupplier, addSupplierCapability, removeSupplierCapability,
    addSupplierTag, removeSupplierTag, setSupplierMetadata, linkSupplierCategories, unlinkSupplierCategories,
    setSupplierFilters, resetSupplierState
} from "@/store/suppliers";
import {
    selectSupplierItems, selectSupplierDetail, selectSupplierSummary, selectSupplierPagination,
    selectSupplierFilters, selectSupplierLoading, selectSupplierError, selectSupplierLastUpdated,
    selectSupplierIsEmpty, selectSupplierHasError, selectSupplierById
} from "@/store/suppliers";
import type { SupplierFilters, SupplierCreatePayload, SupplierUpdatePayload, SupplierBulkUpdateEntry, SupplierStatusUpdatePayload, SupplierBlockPayload, SupplierTagPayload, SupplierCapabilityPayload, SupplierMetadataPayload, SupplierCategoryLinkPayload } from "@/types/suppliers";

export const useSuppliers = (tenantSlug: string) => {
    const dispatch = useAppDispatch();
    const items = useAppSelector(selectSupplierItems);
    const detail = useAppSelector(selectSupplierDetail);
    const summary = useAppSelector(selectSupplierSummary);
    const pagination = useAppSelector(selectSupplierPagination);
    const filters = useAppSelector(selectSupplierFilters);
    const loading = useAppSelector(selectSupplierLoading);
    const error = useAppSelector(selectSupplierError);
    const lastUpdated = useAppSelector(selectSupplierLastUpdated);
    const isEmpty = useAppSelector(selectSupplierIsEmpty);
    const hasError = useAppSelector(selectSupplierHasError);

    const list = useCallback((customFilters: SupplierFilters, signal?: AbortSignal) => {
        return dispatch(fetchSuppliers({ tenantSlug, filters: customFilters, signal })).unwrap();
    }, [dispatch, tenantSlug]);

    const get = useCallback((id: number, signal?: AbortSignal) => {
        return dispatch(fetchSupplierDetail({ tenantSlug, id, signal })).unwrap();
    }, [dispatch, tenantSlug]);

    const getSummary = useCallback((id: number, signal?: AbortSignal) => {
        return dispatch(fetchSupplierSummary({ tenantSlug, id, signal })).unwrap();
    }, [dispatch, tenantSlug]);

    const create = useCallback((payload: SupplierCreatePayload) => {
        return dispatch(createSupplier({ tenantSlug, payload })).unwrap();
    }, [dispatch, tenantSlug]);

    const update = useCallback((id: number, payload: SupplierUpdatePayload) => {
        return dispatch(updateSupplier({ tenantSlug, id, payload })).unwrap();
    }, [dispatch, tenantSlug]);

    const remove = useCallback((id: number) => {
        return dispatch(deleteSupplier({ tenantSlug, id })).unwrap();
    }, [dispatch, tenantSlug]);

    const softRemove = useCallback((id: number) => {
        return dispatch(softDeleteSupplier({ tenantSlug, id })).unwrap();
    }, [dispatch, tenantSlug]);

    const bulkUpdate = useCallback((updates: SupplierBulkUpdateEntry[]) => {
        return dispatch(bulkUpdateSuppliers({ tenantSlug, updates })).unwrap();
    }, [dispatch, tenantSlug]);

    const activate = useCallback((id: number) => dispatch(activateSupplier({ tenantSlug, id })).unwrap(), [dispatch, tenantSlug]);
    const deactivate = useCallback((id: number) => dispatch(deactivateSupplier({ tenantSlug, id })).unwrap(), [dispatch, tenantSlug]);
    const block = useCallback((id: number, payload: SupplierBlockPayload) => dispatch(blockSupplier({ tenantSlug, id, payload })).unwrap(), [dispatch, tenantSlug]);
    const unblock = useCallback((id: number) => dispatch(unblockSupplier({ tenantSlug, id })).unwrap(), [dispatch, tenantSlug]);
    const archive = useCallback((id: number) => dispatch(archiveSupplier({ tenantSlug, id })).unwrap(), [dispatch, tenantSlug]);
    const restore = useCallback((id: number) => dispatch(restoreSupplier({ tenantSlug, id })).unwrap(), [dispatch, tenantSlug]);
    const changeStatus = useCallback((id: number, payload: SupplierStatusUpdatePayload) => dispatch(changeSupplierStatus({ tenantSlug, id, payload })).unwrap(), [dispatch, tenantSlug]);
    const setPreferred = useCallback((id: number) => dispatch(setPreferredSupplier({ tenantSlug, id })).unwrap(), [dispatch, tenantSlug]);
    const unsetPreferred = useCallback((id: number) => dispatch(unsetPreferredSupplier({ tenantSlug, id })).unwrap(), [dispatch, tenantSlug]);
    const addCapability = useCallback((id: number, payload: SupplierCapabilityPayload) => dispatch(addSupplierCapability({ tenantSlug, id, payload })).unwrap(), [dispatch, tenantSlug]);
    const removeCapability = useCallback((id: number, payload: SupplierCapabilityPayload) => dispatch(removeSupplierCapability({ tenantSlug, id, payload })).unwrap(), [dispatch, tenantSlug]);
    const addTag = useCallback((id: number, payload: SupplierTagPayload) => dispatch(addSupplierTag({ tenantSlug, id, payload })).unwrap(), [dispatch, tenantSlug]);
    const removeTag = useCallback((id: number, payload: SupplierTagPayload) => dispatch(removeSupplierTag({ tenantSlug, id, payload })).unwrap(), [dispatch, tenantSlug]);
    const setMetadata = useCallback((id: number, payload: SupplierMetadataPayload) => dispatch(setSupplierMetadata({ tenantSlug, id, payload })).unwrap(), [dispatch, tenantSlug]);
    const linkCategories = useCallback((id: number, payload: SupplierCategoryLinkPayload) => dispatch(linkSupplierCategories({ tenantSlug, id, payload })).unwrap(), [dispatch, tenantSlug]);
    const unlinkCategories = useCallback((id: number, payload: SupplierCategoryLinkPayload) => dispatch(unlinkSupplierCategories({ tenantSlug, id, payload })).unwrap(), [dispatch, tenantSlug]);

    const updateFilters = useCallback((newFilters: Record<string, unknown>) => {
        dispatch(setSupplierFilters(newFilters));
    }, [dispatch]);

    const reset = useCallback(() => {
        dispatch(resetSupplierState());
    }, [dispatch]);

    const getById = useMemo(() => (id: number) => selectSupplierById(id), []);

    return {
        items, detail, summary, pagination, filters, loading, error, lastUpdated, isEmpty, hasError,
        list, get, getSummary, create, update, remove, softRemove, bulkUpdate,
        activate, deactivate, block, unblock, archive, restore, changeStatus,
        setPreferred, unsetPreferred, addCapability, removeCapability,
        addTag, removeTag, setMetadata, linkCategories, unlinkCategories,
        updateFilters, reset, getById
    };
};