// frontend/src/hooks/suppliers/useSupplierBankAccounts.ts

import { useCallback, useEffect } from "react";
import { useAppDispatch, useAppSelector } from "@/store/hooks";
import {
    fetchBankAccounts, fetchBankAccountDetail, fetchBankAccountSensitive, createBankAccount,
    updateBankAccount, deleteBankAccount, restoreBankAccount, setPrimaryBankAccount,
    unsetPrimaryBankAccount, verifyBankAccount, resetBankAccountState,
    selectBankAccountItems, selectBankAccountDetail, selectBankAccountSensitive,
    selectBankAccountLoading, selectBankAccountError
} from "@/store/suppliers";
import type { SupplierBankAccountCreatePayload, SupplierBankAccountUpdatePayload } from "@/types/suppliers";

export const useSupplierBankAccounts = (tenantSlug: string, supplierId: number) => {
    const dispatch = useAppDispatch();
    const items = useAppSelector(selectBankAccountItems);
    const detail = useAppSelector(selectBankAccountDetail);
    const sensitive = useAppSelector(selectBankAccountSensitive);
    const loading = useAppSelector(selectBankAccountLoading);
    const error = useAppSelector(selectBankAccountError);

    useEffect(() => {
        if (supplierId) {
            dispatch(fetchBankAccounts({ tenantSlug, supplierId }));
        }
        return () => { dispatch(resetBankAccountState()); };
    }, [dispatch, tenantSlug, supplierId]);

    const get = useCallback((id: number, signal?: AbortSignal) => dispatch(fetchBankAccountDetail({ tenantSlug, supplierId, id, signal })).unwrap(), [dispatch, tenantSlug, supplierId]);
    const getSensitive = useCallback((id: number, signal?: AbortSignal) => dispatch(fetchBankAccountSensitive({ tenantSlug, supplierId, id, signal })).unwrap(), [dispatch, tenantSlug, supplierId]);
    const create = useCallback((payload: SupplierBankAccountCreatePayload) => dispatch(createBankAccount({ tenantSlug, supplierId, payload })).unwrap(), [dispatch, tenantSlug, supplierId]);
    const update = useCallback((id: number, payload: SupplierBankAccountUpdatePayload) => dispatch(updateBankAccount({ tenantSlug, supplierId, id, payload })).unwrap(), [dispatch, tenantSlug, supplierId]);
    const remove = useCallback((id: number) => dispatch(deleteBankAccount({ tenantSlug, supplierId, id })).unwrap(), [dispatch, tenantSlug, supplierId]);
    const restore = useCallback((id: number) => dispatch(restoreBankAccount({ tenantSlug, supplierId, id })).unwrap(), [dispatch, tenantSlug, supplierId]);
    const setPrimary = useCallback((id: number) => dispatch(setPrimaryBankAccount({ tenantSlug, supplierId, id })).unwrap(), [dispatch, tenantSlug, supplierId]);
    const unsetPrimary = useCallback((id: number) => dispatch(unsetPrimaryBankAccount({ tenantSlug, supplierId, id })).unwrap(), [dispatch, tenantSlug, supplierId]);
    const verify = useCallback((id: number) => dispatch(verifyBankAccount({ tenantSlug, supplierId, id })).unwrap(), [dispatch, tenantSlug, supplierId]);

    return { items, detail, sensitive, loading, error, get, getSensitive, create, update, remove, restore, setPrimary, unsetPrimary, verify };
};