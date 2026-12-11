// frontend/src/store/sales/customer.slice.ts

import { createAsyncThunk, createSlice, type PayloadAction } from "@reduxjs/toolkit";
import { customerService } from "@/services/sales";
import type {
    Customer,
    CustomerBlacklistPayload,
    CustomerContact,
    CustomerContactCreatePayload,
    CustomerContactFilters,
    CustomerContactListItem,
    CustomerContactUpdatePayload,
    CustomerCreatePayload,
    CustomerExportResponse,
    CustomerFilters,
    CustomerListItem,
    CustomerStatusChangePayload,
    CustomerUpdatePayload,
} from "@/types/sales";
import type { SalesEntityState, SalesDetailState } from "../types";
import { applyDetail, applyError, applyLoading, applyPaginated, emptyDetailState, emptyEntityState, type PaginatedPayload } from "./shared";

export const fetchCustomers = createAsyncThunk<PaginatedPayload<CustomerListItem>, { tenantSlug: string; filters?: CustomerFilters }>(
    "sales/customers/fetchList",
    async ({ tenantSlug, filters }) => customerService.list(tenantSlug, filters ?? {}),
);

export const fetchCustomer = createAsyncThunk<Customer, { tenantSlug: string; customerId: string }>(
    "sales/customers/fetchDetail",
    async ({ tenantSlug, customerId }) => customerService.get(tenantSlug, customerId),
);

export const createCustomer = createAsyncThunk<Customer, { tenantSlug: string; payload: CustomerCreatePayload }>(
    "sales/customers/create",
    async ({ tenantSlug, payload }) => customerService.create(tenantSlug, payload),
);

export const updateCustomer = createAsyncThunk<Customer, { tenantSlug: string; customerId: string; payload: CustomerUpdatePayload }>(
    "sales/customers/update",
    async ({ tenantSlug, customerId, payload }) => customerService.update(tenantSlug, customerId, payload),
);

export const deleteCustomer = createAsyncThunk<void, { tenantSlug: string; customerId: string }>(
    "sales/customers/delete",
    async ({ tenantSlug, customerId }) => customerService.remove(tenantSlug, customerId),
);

export const blacklistCustomer = createAsyncThunk<Customer, { tenantSlug: string; customerId: string; payload: CustomerBlacklistPayload }>(
    "sales/customers/blacklist",
    async ({ tenantSlug, customerId, payload }) => customerService.blacklist(tenantSlug, customerId, payload),
);

export const unblacklistCustomer = createAsyncThunk<Customer, { tenantSlug: string; customerId: string }>(
    "sales/customers/unblacklist",
    async ({ tenantSlug, customerId }) => customerService.unblacklist(tenantSlug, customerId),
);

export const changeCustomerStatus = createAsyncThunk<Customer, { tenantSlug: string; customerId: string; payload: CustomerStatusChangePayload }>(
    "sales/customers/status",
    async ({ tenantSlug, customerId, payload }) => customerService.changeStatus(tenantSlug, customerId, payload),
);

export const exportCustomers = createAsyncThunk<CustomerExportResponse, { tenantSlug: string; filters?: CustomerFilters }>(
    "sales/customers/export",
    async ({ tenantSlug, filters }) => customerService.export(tenantSlug, filters ?? {}),
);

export const fetchCustomerContacts = createAsyncThunk<PaginatedPayload<CustomerContactListItem>, { tenantSlug: string; filters: CustomerContactFilters }>(
    "sales/customerContacts/fetchList",
    async ({ tenantSlug, filters }) => customerService.listContacts(tenantSlug, filters),
);

export const fetchCustomerContact = createAsyncThunk<CustomerContact, { tenantSlug: string; contactId: string }>(
    "sales/customerContacts/fetchDetail",
    async ({ tenantSlug, contactId }) => customerService.getContact(tenantSlug, contactId),
);

export const createCustomerContact = createAsyncThunk<CustomerContact, { tenantSlug: string; payload: CustomerContactCreatePayload }>(
    "sales/customerContacts/create",
    async ({ tenantSlug, payload }) => customerService.createContact(tenantSlug, payload),
);

export const updateCustomerContact = createAsyncThunk<CustomerContact, { tenantSlug: string; contactId: string; payload: CustomerContactUpdatePayload }>(
    "sales/customerContacts/update",
    async ({ tenantSlug, contactId, payload }) => customerService.updateContact(tenantSlug, contactId, payload),
);

export const deleteCustomerContact = createAsyncThunk<void, { tenantSlug: string; contactId: string }>(
    "sales/customerContacts/delete",
    async ({ tenantSlug, contactId }) => customerService.removeContact(tenantSlug, contactId),
);

export const setPrimaryCustomerContact = createAsyncThunk<CustomerContact, { tenantSlug: string; contactId: string }>(
    "sales/customerContacts/setPrimary",
    async ({ tenantSlug, contactId }) => customerService.setPrimaryContact(tenantSlug, contactId),
);

export const deactivateCustomerContact = createAsyncThunk<CustomerContact, { tenantSlug: string; contactId: string }>(
    "sales/customerContacts/deactivate",
    async ({ tenantSlug, contactId }) => customerService.deactivateContact(tenantSlug, contactId),
);

interface CustomerSliceState {
    customers: SalesEntityState<Customer, CustomerListItem>;
    customerDetail: SalesDetailState<Customer>;
    customerContacts: SalesEntityState<CustomerContact, CustomerContactListItem>;
    customerContactDetail: SalesDetailState<CustomerContact>;
}

const initialState: CustomerSliceState = {
    customers: emptyEntityState<Customer, CustomerListItem>(),
    customerDetail: emptyDetailState<Customer>(),
    customerContacts: emptyEntityState<CustomerContact, CustomerContactListItem>(),
    customerContactDetail: emptyDetailState<CustomerContact>(),
};

export const customerSlice = createSlice({
    name: "salesCustomers",
    initialState,
    reducers: {
        setCustomerFilters: (state, action: PayloadAction<Record<string, unknown>>) => {
            state.customers.filters = action.payload;
        },
        clearCustomerDetail: (state) => {
            state.customerDetail = emptyDetailState<Customer>();
        },
    },
    extraReducers: (builder) => {
        builder
            .addCase(fetchCustomers.pending, (state) => applyLoading(state.customers))
            .addCase(fetchCustomers.fulfilled, (state, action) => applyPaginated<Customer, CustomerListItem>(state.customers, action))
            .addCase(fetchCustomers.rejected, (state, action) => applyError(state.customers, action.error.message ?? "Failed to fetch customers"))

            .addCase(fetchCustomer.pending, (state) => applyLoading(state.customerDetail))
            .addCase(fetchCustomer.fulfilled, (state, action) => applyDetail(state.customerDetail, action))
            .addCase(fetchCustomer.rejected, (state, action) => applyError(state.customerDetail, action.error.message ?? "Failed to fetch customer"))

            .addCase(createCustomer.fulfilled, (state, action) => {
                state.customerDetail.data = action.payload;
                state.customerDetail.loading = false;
                state.customerDetail.error = null;
                state.customerDetail.lastUpdated = Date.now();
            })
            .addCase(updateCustomer.fulfilled, (state, action) => {
                state.customerDetail.data = action.payload;
                state.customerDetail.lastUpdated = Date.now();
            })
            .addCase(blacklistCustomer.fulfilled, (state, action) => {
                state.customerDetail.data = action.payload;
                state.customerDetail.lastUpdated = Date.now();
            })
            .addCase(unblacklistCustomer.fulfilled, (state, action) => {
                state.customerDetail.data = action.payload;
                state.customerDetail.lastUpdated = Date.now();
            })
            .addCase(changeCustomerStatus.fulfilled, (state, action) => {
                state.customerDetail.data = action.payload;
                state.customerDetail.lastUpdated = Date.now();
            })
            .addCase(deleteCustomer.fulfilled, (state, action) => {
                state.customers.items = state.customers.items.filter((c) => c.id !== action.meta.arg.customerId);
                state.customerDetail.data = null;
            })

            .addCase(fetchCustomerContacts.pending, (state) => applyLoading(state.customerContacts))
            .addCase(fetchCustomerContacts.fulfilled, (state, action) => applyPaginated<CustomerContact, CustomerContactListItem>(state.customerContacts, action))
            .addCase(fetchCustomerContacts.rejected, (state, action) => applyError(state.customerContacts, action.error.message ?? "Failed to fetch contacts"))

            .addCase(fetchCustomerContact.pending, (state) => applyLoading(state.customerContactDetail))
            .addCase(fetchCustomerContact.fulfilled, (state, action) => applyDetail(state.customerContactDetail, action))
            .addCase(fetchCustomerContact.rejected, (state, action) => applyError(state.customerContactDetail, action.error.message ?? "Failed to fetch contact"))

            .addCase(createCustomerContact.fulfilled, (state, action) => {
                state.customerContactDetail.data = action.payload;
                state.customerContactDetail.lastUpdated = Date.now();
            })
            .addCase(updateCustomerContact.fulfilled, (state, action) => {
                state.customerContactDetail.data = action.payload;
                state.customerContactDetail.lastUpdated = Date.now();
            })
            .addCase(deleteCustomerContact.fulfilled, (state, action) => {
                state.customerContacts.items = state.customerContacts.items.filter((c) => c.id !== action.meta.arg.contactId);
                state.customerContactDetail.data = null;
            })
            .addCase(setPrimaryCustomerContact.fulfilled, (state, action) => {
                state.customerContactDetail.data = action.payload;
                state.customerContactDetail.lastUpdated = Date.now();
            })
            .addCase(deactivateCustomerContact.fulfilled, (state, action) => {
                state.customerContactDetail.data = action.payload;
                state.customerContactDetail.lastUpdated = Date.now();
            });
    },
});

export const { setCustomerFilters, clearCustomerDetail } = customerSlice.actions;
export default customerSlice.reducer;