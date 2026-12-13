import { INVENTORY_API } from "@/constants/api/inventory";
import { InventoryBaseService, type InventoryPaginatedResult, type InventoryRequestOptions } from "./base.service";
import type { StockCount, CreateCountPayload, SubmitCountPayload, VarianceReport } from "@/types/inventory";

export class CountService extends InventoryBaseService {
    async list(tenantSlug: string, filters?: Record<string, unknown>, options?: InventoryRequestOptions): Promise<InventoryPaginatedResult<StockCount>> {
        return this.requestPaginated<StockCount>({
            method: "GET",
            url: INVENTORY_API.count.list(tenantSlug),
            params: filters,
        }, options);
    }

    async detail(tenantSlug: string, id: string, options?: InventoryRequestOptions): Promise<StockCount> {
        return this.request<StockCount>({
            method: "GET",
            url: INVENTORY_API.count.detail(tenantSlug, id),
        }, options);
    }

    async create(tenantSlug: string, payload: CreateCountPayload, options?: InventoryRequestOptions): Promise<StockCount> {
        return this.request<StockCount>({
            method: "POST",
            url: INVENTORY_API.count.list(tenantSlug),
            data: payload,
        }, options);
    }

    async submit(tenantSlug: string, id: string, payload: SubmitCountPayload, options?: InventoryRequestOptions): Promise<StockCount> {
        return this.request<StockCount>({
            method: "POST",
            url: INVENTORY_API.count.submit(tenantSlug, id),
            data: payload,
        }, options);
    }

    async review(tenantSlug: string, id: string, options?: InventoryRequestOptions): Promise<StockCount> {
        return this.request<StockCount>({
            method: "POST",
            url: INVENTORY_API.count.review(tenantSlug, id),
        }, options);
    }

    async post(tenantSlug: string, id: string, idempotencyKey: string, payload?: { reason?: string, note?: string }, options?: InventoryRequestOptions): Promise<StockCount> {
        return this.request<StockCount>({
            method: "POST",
            url: INVENTORY_API.count.post(tenantSlug, id),
            data: payload,
            headers: { "Idempotency-Key": idempotencyKey },
        }, options);
    }

    async cancel(tenantSlug: string, id: string, options?: InventoryRequestOptions): Promise<StockCount> {
        return this.request<StockCount>({
            method: "POST",
            url: INVENTORY_API.count.cancel(tenantSlug, id),
        }, options);
    }

    async variance(tenantSlug: string, id: string, options?: InventoryRequestOptions): Promise<VarianceReport> {
        return this.request<VarianceReport>({
            method: "GET",
            url: INVENTORY_API.count.variance(tenantSlug, id),
        }, options);
    }
}

export const countService = new CountService();