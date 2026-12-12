// frontend/src/services/suppliers/quota.service.ts

import { BaseService, type RequestOptions } from "./base.service";
import { SUPPLIERS_API } from "@/constants/api/suppliers";
import type { SupplierQuota, SupplierQuotaDetailResponse, SupplierQuotaKey, SupplierQuotaSnapshotEntry, SupplierQuotaCapacityResponse } from "@/types/suppliers";

export class QuotaService extends BaseService {
    async list(tenantSlug: string, options?: RequestOptions): Promise<SupplierQuota[]> {
        return this.request<SupplierQuota[]>({
            url: SUPPLIERS_API.quota.list(tenantSlug),
            method: "GET",
        }, options);
    }

    async getSnapshot(tenantSlug: string, options?: RequestOptions): Promise<SupplierQuotaSnapshotEntry[]> {
        return this.request<SupplierQuotaSnapshotEntry[]>({
            url: SUPPLIERS_API.quota.snapshot(tenantSlug),
            method: "GET",
        }, options);
    }

    async get(tenantSlug: string, key: SupplierQuotaKey, options?: RequestOptions): Promise<SupplierQuotaDetailResponse> {
        return this.request<SupplierQuotaDetailResponse>({
            url: SUPPLIERS_API.quota.detail(tenantSlug, key),
            method: "GET",
        }, options);
    }

    async setLimit(tenantSlug: string, key: SupplierQuotaKey, limit: number, options?: RequestOptions): Promise<SupplierQuota> {
        return this.request<SupplierQuota>({
            url: SUPPLIERS_API.quota.setLimit(tenantSlug, key),
            method: "POST",
            data: { limit },
        }, options);
    }

    async setUsage(tenantSlug: string, key: SupplierQuotaKey, used: number, options?: RequestOptions): Promise<SupplierQuota> {
        return this.request<SupplierQuota>({
            url: SUPPLIERS_API.quota.setUsage(tenantSlug, key),
            method: "POST",
            data: { used },
        }, options);
    }

    async increment(tenantSlug: string, key: SupplierQuotaKey, amount = 1, options?: RequestOptions): Promise<SupplierQuota> {
        return this.request<SupplierQuota>({
            url: SUPPLIERS_API.quota.increment(tenantSlug, key),
            method: "POST",
            params: { amount },
        }, options);
    }

    async decrement(tenantSlug: string, key: SupplierQuotaKey, amount = 1, options?: RequestOptions): Promise<SupplierQuota> {
        return this.request<SupplierQuota>({
            url: SUPPLIERS_API.quota.decrement(tenantSlug, key),
            method: "POST",
            params: { amount },
        }, options);
    }

    async reset(tenantSlug: string, key: SupplierQuotaKey, options?: RequestOptions): Promise<SupplierQuota> {
        return this.request<SupplierQuota>({
            url: SUPPLIERS_API.quota.reset(tenantSlug, key),
            method: "POST",
        }, options);
    }

    async hasCapacity(tenantSlug: string, key: SupplierQuotaKey, increment = 1, options?: RequestOptions): Promise<SupplierQuotaCapacityResponse> {
        return this.request<SupplierQuotaCapacityResponse>({
            url: SUPPLIERS_API.quota.hasCapacity(tenantSlug, key),
            method: "GET",
            params: { increment },
        }, options);
    }

    async ensureDefaults(tenantSlug: string, options?: RequestOptions): Promise<SupplierQuota[]> {
        return this.request<SupplierQuota[]>({
            url: SUPPLIERS_API.quota.ensureDefaults(tenantSlug),
            method: "POST",
        }, options);
    }
}

export const quotaService = new QuotaService();