// frontend/src/store/sales/selectors/customer.selectors.ts

import { createSelector } from "@reduxjs/toolkit";
import type { RootState } from "@/store/types";
import type { CustomerListItem } from "@/types/sales";
import * as base from "./base.selectors";

export const selectCustomerState = (state: RootState) => state.sales.customers.customers;
export const selectCustomerDetailState = (state: RootState) => state.sales.customers.customerDetail;
export const selectCustomerContactState = (state: RootState) => state.sales.customers.customerContacts;
export const selectCustomerContactDetailState = (state: RootState) => state.sales.customers.customerContactDetail;

export const selectCustomers = (state: RootState) => base.selectItems(selectCustomerState(state));
export const selectCustomerMeta = (state: RootState) => base.selectMeta(selectCustomerState(state));
export const selectCustomersLoading = (state: RootState) => base.selectLoading(selectCustomerState(state));
export const selectCustomersError = (state: RootState) => base.selectError(selectCustomerState(state));
export const selectCustomerFilters = (state: RootState) => base.selectFilters(selectCustomerState(state));

export const selectCustomerById = (state: RootState, id: string) => base.selectById(selectCustomerState(state), id);
export const selectCustomerDetail = (state: RootState) => base.selectEntity(selectCustomerDetailState(state));
export const selectCustomerDetailLoading = (state: RootState) => base.selectLoading(selectCustomerDetailState(state));
export const selectCustomerDetailError = (state: RootState) => base.selectError(selectCustomerDetailState(state));

export const selectCustomerContacts = (state: RootState) => base.selectItems(selectCustomerContactState(state));
export const selectCustomerContactMeta = (state: RootState) => base.selectMeta(selectCustomerContactState(state));
export const selectCustomerContactsLoading = (state: RootState) => base.selectLoading(selectCustomerContactState(state));
export const selectCustomerContactById = (state: RootState, id: string) => base.selectById(selectCustomerContactState(state), id);
export const selectCustomerContactDetail = (state: RootState) => base.selectEntity(selectCustomerContactDetailState(state));

export const selectActiveCustomers = createSelector([selectCustomers], (customers: CustomerListItem[]) =>
    customers.filter((c) => c.status === "active"),
);

export const selectBlacklistedCustomers = createSelector([selectCustomers], (customers: CustomerListItem[]) =>
    customers.filter((c) => c.status === "blacklisted"),
);

export const selectPrimaryCustomerContact = createSelector(
    [selectCustomerContacts],
    (contacts) => contacts.find((c) => c.is_primary && c.is_active) ?? null,
);