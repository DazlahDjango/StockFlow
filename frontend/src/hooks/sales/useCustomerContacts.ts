// frontend/src/hooks/sales/useCustomerContacts.ts

import { useCallback, useMemo } from "react";
import { useAppDispatch, useAppSelector } from "@/store/hooks";
import {
    fetchCustomerContacts,
    fetchCustomerContact,
    createCustomerContact,
    updateCustomerContact,
    deleteCustomerContact,
    setPrimaryCustomerContact,
    deactivateCustomerContact,
    selectCustomerContacts,
    selectCustomerContactsLoading,
    selectCustomerContactMeta,
    selectCustomerContactDetail,
    selectCustomerContactById,
    selectPrimaryCustomerContact,
} from "@/store/sales";
import type {
    CustomerContact,
    CustomerContactCreatePayload,
    CustomerContactFilters,
    CustomerContactListItem,
    CustomerContactUpdatePayload,
} from "@/types/sales";

export interface UseCustomerContactsResult {
    items: CustomerContactListItem[];
    loading: boolean;
    meta: { page: number; pageSize: number; totalCount: number; totalPages: number };
    detail: CustomerContact | null;
    primary: CustomerContactListItem | null;
    fetchAll: (filters: CustomerContactFilters) => Promise<void>;
    fetchOne: (contactId: string) => Promise<CustomerContact>;
    create: (payload: CustomerContactCreatePayload) => Promise<CustomerContact>;
    update: (contactId: string, payload: CustomerContactUpdatePayload) => Promise<CustomerContact>;
    remove: (contactId: string) => Promise<void>;
    setPrimary: (contactId: string) => Promise<CustomerContact>;
    deactivate: (contactId: string) => Promise<CustomerContact>;
    getById: (contactId: string) => CustomerContactListItem | null;
}

export const useCustomerContacts = (tenantSlug: string): UseCustomerContactsResult => {
    const dispatch = useAppDispatch();
    const items = useAppSelector(selectCustomerContacts);
    const loading = useAppSelector(selectCustomerContactsLoading);
    const meta = useAppSelector(selectCustomerContactMeta);
    const detail = useAppSelector(selectCustomerContactDetail);
    const primary = useAppSelector(selectPrimaryCustomerContact);

    const fetchAll = useCallback(async (filters: CustomerContactFilters) => { await dispatch(fetchCustomerContacts({ tenantSlug, filters })).unwrap(); }, [dispatch, tenantSlug]);
    const fetchOne = useCallback(async (contactId: string) => dispatch(fetchCustomerContact({ tenantSlug, contactId })).unwrap(), [dispatch, tenantSlug]);
    const create = useCallback(async (payload: CustomerContactCreatePayload) => dispatch(createCustomerContact({ tenantSlug, payload })).unwrap(), [dispatch, tenantSlug]);
    const update = useCallback(async (contactId: string, payload: CustomerContactUpdatePayload) => dispatch(updateCustomerContact({ tenantSlug, contactId, payload })).unwrap(), [dispatch, tenantSlug]);
    const remove = useCallback(async (contactId: string) => { await dispatch(deleteCustomerContact({ tenantSlug, contactId })).unwrap(); }, [dispatch, tenantSlug]);
    const setPrimary = useCallback(async (contactId: string) => dispatch(setPrimaryCustomerContact({ tenantSlug, contactId })).unwrap(), [dispatch, tenantSlug]);
    const deactivate = useCallback(async (contactId: string) => dispatch(deactivateCustomerContact({ tenantSlug, contactId })).unwrap(), [dispatch, tenantSlug]);
    const getById = useCallback((contactId: string) => selectCustomerContactById({ sales: { customers: { customerContacts: { items, byId: {}, meta, filters: {}, loading, error: null, lastUpdated: null } } } } as never, contactId), [items, meta, loading]);

    return useMemo(() => ({ items, loading, meta, detail, primary, fetchAll, fetchOne, create, update, remove, setPrimary, deactivate, getById }), [items, loading, meta, detail, primary, fetchAll, fetchOne, create, update, remove, setPrimary, deactivate, getById]);
};