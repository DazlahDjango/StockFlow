// frontend/src/hooks/suppliers/useSupplierContacts.ts

import { useCallback, useEffect } from "react";
import { useAppDispatch, useAppSelector } from "@/store/hooks";
import {
    fetchContacts, fetchContactDetail, createContact, updateContact, deleteContact,
    restoreContact, setPrimaryContact, unsetPrimaryContact, resetContactState,
    selectContactItems, selectContactDetail, selectContactLoading, selectContactError
} from "@/store/suppliers";
import type { SupplierContactCreatePayload, SupplierContactUpdatePayload } from "@/types/suppliers";

export const useSupplierContacts = (tenantSlug: string, supplierId: number) => {
    const dispatch = useAppDispatch();
    const items = useAppSelector(selectContactItems);
    const detail = useAppSelector(selectContactDetail);
    const loading = useAppSelector(selectContactLoading);
    const error = useAppSelector(selectContactError);

    useEffect(() => {
        if (supplierId) {
            dispatch(fetchContacts({ tenantSlug, supplierId }));
        }
        return () => { dispatch(resetContactState()); };
    }, [dispatch, tenantSlug, supplierId]);

    const get = useCallback((id: number, signal?: AbortSignal) => dispatch(fetchContactDetail({ tenantSlug, supplierId, id, signal })).unwrap(), [dispatch, tenantSlug, supplierId]);
    const create = useCallback((payload: SupplierContactCreatePayload) => dispatch(createContact({ tenantSlug, supplierId, payload })).unwrap(), [dispatch, tenantSlug, supplierId]);
    const update = useCallback((id: number, payload: SupplierContactUpdatePayload) => dispatch(updateContact({ tenantSlug, supplierId, id, payload })).unwrap(), [dispatch, tenantSlug, supplierId]);
    const remove = useCallback((id: number) => dispatch(deleteContact({ tenantSlug, supplierId, id })).unwrap(), [dispatch, tenantSlug, supplierId]);
    const restore = useCallback((id: number) => dispatch(restoreContact({ tenantSlug, supplierId, id })).unwrap(), [dispatch, tenantSlug, supplierId]);
    const setPrimary = useCallback((id: number) => dispatch(setPrimaryContact({ tenantSlug, supplierId, id })).unwrap(), [dispatch, tenantSlug, supplierId]);
    const unsetPrimary = useCallback((id: number) => dispatch(unsetPrimaryContact({ tenantSlug, supplierId, id })).unwrap(), [dispatch, tenantSlug, supplierId]);

    return { items, detail, loading, error, get, create, update, remove, restore, setPrimary, unsetPrimary };
};