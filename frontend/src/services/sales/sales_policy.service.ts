// frontend/src/services/sales/sales_policy.service.ts

import { SALES_API } from "@/constants/api/sales";
import type { SalesPolicy, SalesPolicyFilters, SalesPolicyListItem, SalesPolicySnapshot, SalesPolicyUpdatePayload } from "@/types/sales";
import { buildSalesQuery, SalesBaseService, type SalesPaginatedResult, type SalesRequestOptions } from "./base.service";

export class SalesPolicyService extends SalesBaseService {
    async list(tenantSlug: string, filters: SalesPolicyFilters = {}, options: SalesRequestOptions = {}): Promise<SalesPaginatedResult<SalesPolicyListItem>> {
        return this.requestPaginated<SalesPolicyListItem>({ url: SALES_API.policies(tenantSlug), method: "GET", params: buildSalesQuery(filters) }, options);
    }

    async get(tenantSlug: string, policyId: string, options: SalesRequestOptions = {}): Promise<SalesPolicy> {
        return this.request<SalesPolicy>({ url: SALES_API.policyDetail(tenantSlug, policyId), method: "GET" }, options);
    }

    async update(tenantSlug: string, policyId: string, payload: SalesPolicyUpdatePayload, options: SalesRequestOptions = {}): Promise<SalesPolicy> {
        return this.request<SalesPolicy>({ url: SALES_API.policyDetail(tenantSlug, policyId), method: "PATCH", data: payload }, options);
    }

    async snapshot(tenantSlug: string, options: SalesRequestOptions = {}): Promise<SalesPolicySnapshot> {
        return this.request<SalesPolicySnapshot>({ url: SALES_API.policySnapshot(tenantSlug), method: "GET" }, options);
    }
}

export const salesPolicyService = new SalesPolicyService();