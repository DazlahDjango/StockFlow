// frontend/src/hooks/sales/useCustomers.ts

import { useCallback, useMemo } from "react";
import { useAppDispatch, useAppSelector } from "@/store/hooks";
import {
    fetchCustomers,
    fetchCustomer,
    createCustomer,
    updateCustomer,
    deleteCustomer,
    blacklistCustomer,
    unblacklistCustomer,
    changeCustomerStatus,
    exportCustomers,
    setCustomerFilters,
    clearCustomerDetail,
    selectCustomers,
    selectCustomersLoading,
    selectCustomersError,
    selectCustomerMeta,
    selectCustomerFilters,
    selectCustomerDetail,
    selectCustomerDetailLoading,
    selectCustomerDetailError,
    selectCustomerById,
    selectActiveCustomers,
    selectBlacklistedCustomers,
} from "@/store/sales";
import type {
    Customer,
    CustomerBlacklistPayload,
    CustomerCreatePayload,
    CustomerExportResponse,
    CustomerFilters,
    CustomerListItem,
    CustomerStatusChangePayload,
    CustomerUpdatePayload,
} from "@/types/sales";

export interface UseCustomersResult {
    items: CustomerListItem[];
    loading: boolean;
    error: string | null;
    meta: { page: number; pageSize: number; totalCount: number; totalPages: number };
    filters: Record<string, unknown>;
    active: CustomerListItem[];
    blacklisted: CustomerListItem[];
    detail: Customer | null;
    detailLoading: boolean;
    detailError: string | null;
    fetchAll: (filters?: CustomerFilters) => Promise<void>;
    fetchOne: (customerId: string) => Promise<Customer>;
    create: (payload: CustomerCreatePayload) => Promise<Customer>;
    update: (customerId: string, payload: CustomerUpdatePayload) => Promise<Customer>;
    remove: (customerId: string) => Promise<void>;
    blacklist: (customerId: string, payload: CustomerBlacklistPayload) => Promise<Customer>;
    unblacklist: (customerId: string) => Promise<Customer>;
    changeStatus: (customerId: string, payload: CustomerStatusChangePayload) => Promise<Customer>;
    exportData: (filters?: CustomerFilters) => Promise<CustomerExportResponse>;
    setFilters: (filters: Record<string, unknown>) => void;
    clear: () => void;
    getById: (customerId: string) => CustomerListItem | null;
}

export const useCustomers = (tenantSlug: string): UseCustomersResult => {
    const dispatch = useAppDispatch();
    const items = useAppSelector(selectCustomers);
    const loading = useAppSelector(selectCustomersLoading);
    const error = useAppSelector(selectCustomersError);
    const meta = useAppSelector(selectCustomerMeta);
    const filters = useAppSelector(selectCustomerFilters);
    const detail = useAppSelector(selectCustomerDetail);
    const detailLoading = useAppSelector(selectCustomerDetailLoading);
    const detailError = useAppSelector(selectCustomerDetailError);
    const active = useAppSelector(selectActiveCustomers);
    const blacklisted = useAppSelector(selectBlacklistedCustomers);

    const fetchAll = useCallback(async (next?: CustomerFilters) => { await dispatch(fetchCustomers({ tenantSlug, filters: next })).unwrap(); }, [dispatch, tenantSlug]);
    const fetchOne = useCallback(async (customerId: string) => dispatch(fetchCustomer({ tenantSlug, customerId })).unwrap(), [dispatch, tenantSlug]);
    const create = useCallback(async (payload: CustomerCreatePayload) => dispatch(createCustomer({ tenantSlug, payload })).unwrap(), [dispatch, tenantSlug]);
    const update = useCallback(async (customerId: string, payload: CustomerUpdatePayload) => dispatch(updateCustomer({ tenantSlug, customerId, payload })).unwrap(), [dispatch, tenantSlug]);
    const remove = useCallback(async (customerId: string) => { await dispatch(deleteCustomer({ tenantSlug, customerId })).unwrap(); }, [dispatch, tenantSlug]);
    const blacklist = useCallback(async (customerId: string, payload: CustomerBlacklistPayload) => dispatch(blacklistCustomer({ tenantSlug, customerId, payload })).unwrap(), [dispatch, tenantSlug]);
    const unblacklist = useCallback(async (customerId: string) => dispatch(unblacklistCustomer({ tenantSlug, customerId })).unwrap(), [dispatch, tenantSlug]);
    const changeStatus = useCallback(async (customerId: string, payload: CustomerStatusChangePayload) => dispatch(changeCustomerStatus({ tenantSlug, customerId, payload })).unwrap(), [dispatch, tenantSlug]);
    const exportData = useCallback(async (next?: CustomerFilters) => dispatch(exportCustomers({ tenantSlug, filters: next })).unwrap(), [dispatch, tenantSlug]);
    const setFilters = useCallback((next: Record<string, unknown>) => dispatch(setCustomerFilters(next)), [dispatch]);
    const clear = useCallback(() => dispatch(clearCustomerDetail()), [dispatch]);
    const getById = useCallback((customerId: string) => selectCustomerById({ sales: { customers: { customers: { items, byId: {}, meta, filters, loading, error, lastUpdated: null } } } } as never, customerId), [items, meta, filters, loading, error]);

    return useMemo(() => ({ items, loading, error, meta, filters, active, blacklisted, detail, detailLoading, detailError, fetchAll, fetchOne, create, update, remove, blacklist, unblacklist, changeStatus, exportData, setFilters, clear, getById }), [items, loading, error, meta, filters, active, blacklisted, detail, detailLoading, detailError, fetchAll, fetchOne, create, update, remove, blacklist, unblacklist, changeStatus, exportData, setFilters, clear, getById]);
};