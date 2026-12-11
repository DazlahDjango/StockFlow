// frontend/src/services/sales/customer.service.ts

import { SALES_API } from "@/constants/api/sales";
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
import { buildSalesQuery, SalesBaseService, type SalesPaginatedResult, type SalesRequestOptions } from "./base.service";

export class CustomerService extends SalesBaseService {
    async list(tenantSlug: string, filters: CustomerFilters = {}, options: SalesRequestOptions = {}): Promise<SalesPaginatedResult<CustomerListItem>> {
        return this.requestPaginated<CustomerListItem>({ url: SALES_API.customers(tenantSlug), method: "GET", params: buildSalesQuery(filters) }, options);
    }

    async get(tenantSlug: string, customerId: string, options: SalesRequestOptions = {}): Promise<Customer> {
        return this.request<Customer>({ url: SALES_API.customerDetail(tenantSlug, customerId), method: "GET" }, options);
    }

    async create(tenantSlug: string, payload: CustomerCreatePayload, options: SalesRequestOptions = {}): Promise<Customer> {
        return this.request<Customer>({ url: SALES_API.customers(tenantSlug), method: "POST", data: payload }, options);
    }

    async update(tenantSlug: string, customerId: string, payload: CustomerUpdatePayload, options: SalesRequestOptions = {}): Promise<Customer> {
        return this.request<Customer>({ url: SALES_API.customerDetail(tenantSlug, customerId), method: "PATCH", data: payload }, options);
    }

    async remove(tenantSlug: string, customerId: string, options: SalesRequestOptions = {}): Promise<void> {
        return this.requestVoid({ url: SALES_API.customerDetail(tenantSlug, customerId), method: "DELETE" }, options);
    }

    async blacklist(tenantSlug: string, customerId: string, payload: CustomerBlacklistPayload, options: SalesRequestOptions = {}): Promise<Customer> {
        return this.request<Customer>({ url: SALES_API.customerBlacklist(tenantSlug, customerId), method: "POST", data: payload }, options);
    }

    async unblacklist(tenantSlug: string, customerId: string, options: SalesRequestOptions = {}): Promise<Customer> {
        return this.request<Customer>({ url: SALES_API.customerUnblacklist(tenantSlug, customerId), method: "POST", data: {} }, options);
    }

    async changeStatus(tenantSlug: string, customerId: string, payload: CustomerStatusChangePayload, options: SalesRequestOptions = {}): Promise<Customer> {
        return this.request<Customer>({ url: SALES_API.customerStatus(tenantSlug, customerId), method: "POST", data: payload }, options);
    }

    async export(tenantSlug: string, filters: CustomerFilters = {}, options: SalesRequestOptions = {}): Promise<CustomerExportResponse> {
        return this.request<CustomerExportResponse>({ url: SALES_API.customerExport(tenantSlug), method: "GET", params: buildSalesQuery(filters) }, options);
    }

    async listContacts(tenantSlug: string, filters: CustomerContactFilters, options: SalesRequestOptions = {}): Promise<SalesPaginatedResult<CustomerContactListItem>> {
        return this.requestPaginated<CustomerContactListItem>({ url: SALES_API.customerContacts(tenantSlug), method: "GET", params: buildSalesQuery(filters) }, options);
    }

    async getContact(tenantSlug: string, contactId: string, options: SalesRequestOptions = {}): Promise<CustomerContact> {
        return this.request<CustomerContact>({ url: SALES_API.customerContactDetail(tenantSlug, contactId), method: "GET" }, options);
    }

    async createContact(tenantSlug: string, payload: CustomerContactCreatePayload, options: SalesRequestOptions = {}): Promise<CustomerContact> {
        return this.request<CustomerContact>({ url: SALES_API.customerContacts(tenantSlug), method: "POST", data: payload }, options);
    }

    async updateContact(tenantSlug: string, contactId: string, payload: CustomerContactUpdatePayload, options: SalesRequestOptions = {}): Promise<CustomerContact> {
        return this.request<CustomerContact>({ url: SALES_API.customerContactDetail(tenantSlug, contactId), method: "PATCH", data: payload }, options);
    }

    async removeContact(tenantSlug: string, contactId: string, options: SalesRequestOptions = {}): Promise<void> {
        return this.requestVoid({ url: SALES_API.customerContactDetail(tenantSlug, contactId), method: "DELETE" }, options);
    }

    async setPrimaryContact(tenantSlug: string, contactId: string, options: SalesRequestOptions = {}): Promise<CustomerContact> {
        return this.request<CustomerContact>({ url: SALES_API.customerContactPrimary(tenantSlug, contactId), method: "POST", data: {} }, options);
    }

    async deactivateContact(tenantSlug: string, contactId: string, options: SalesRequestOptions = {}): Promise<CustomerContact> {
        return this.request<CustomerContact>({ url: SALES_API.customerContactDeactivate(tenantSlug, contactId), method: "POST", data: {} }, options);
    }
}

export const customerService = new CustomerService();