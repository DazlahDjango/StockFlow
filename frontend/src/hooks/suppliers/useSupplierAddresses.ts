// frontend/src/hooks/suppliers/useSupplierAddresses.ts

import { useCallback, useEffect } from "react";
import { useAppDispatch, useAppSelector } from "@/store/hooks";
import {
    fetchAddresses, fetchAddressDetail, createAddress, updateAddress, deleteAddress,
    restoreAddress, setDefaultAddress, unsetDefaultAddress, resetAddressState,
    selectAddressItems, selectAddressDetail, selectAddressLoading, selectAddressError
} from "@/store/suppliers";
import type { SupplierAddressCreatePayload, SupplierAddressUpdatePayload } from "@/types/suppliers";

export const useSupplierAddresses = (tenantSlug: string, supplierId: number) => {
    const dispatch = useAppDispatch();
    const items = useAppSelector(selectAddressItems);
    const detail = useAppSelector(selectAddressDetail);
    const loading = useAppSelector(selectAddressLoading);
    const error = useAppSelector(selectAddressError);

    useEffect(() => {
        if (supplierId) {
            dispatch(fetchAddresses({ tenantSlug, supplierId }));
        }
        return () => { dispatch(resetAddressState()); };
    }, [dispatch, tenantSlug, supplierId]);

    const get = useCallback((id: number, signal?: AbortSignal) => dispatch(fetchAddressDetail({ tenantSlug, supplierId, id, signal })).unwrap(), [dispatch, tenantSlug, supplierId]);
    const create = useCallback((payload: SupplierAddressCreatePayload) => dispatch(createAddress({ tenantSlug, supplierId, payload })).unwrap(), [dispatch, tenantSlug, supplierId]);
    const update = useCallback((id: number, payload: SupplierAddressUpdatePayload) => dispatch(updateAddress({ tenantSlug, supplierId, id, payload })).unwrap(), [dispatch, tenantSlug, supplierId]);
    const remove = useCallback((id: number) => dispatch(deleteAddress({ tenantSlug, supplierId, id })).unwrap(), [dispatch, tenantSlug, supplierId]);
    const restore = useCallback((id: number) => dispatch(restoreAddress({ tenantSlug, supplierId, id })).unwrap(), [dispatch, tenantSlug, supplierId]);
    const setDefault = useCallback((id: number) => dispatch(setDefaultAddress({ tenantSlug, supplierId, id })).unwrap(), [dispatch, tenantSlug, supplierId]);
    const unsetDefault = useCallback((id: number) => dispatch(unsetDefaultAddress({ tenantSlug, supplierId, id })).unwrap(), [dispatch, tenantSlug, supplierId]);

    return { items, detail, loading, error, get, create, update, remove, restore, setDefault, unsetDefault };
};