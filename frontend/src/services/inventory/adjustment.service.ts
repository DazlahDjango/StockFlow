import { INVENTORY_API } from "@/constants/api/inventory";
import { InventoryBaseService, type InventoryPaginatedResult, type InventoryRequestOptions } from "./base.service";
import type { StockAdjustment, CreateAdjustmentPayload } from "@/types/inventory";

export class AdjustmentService extends InventoryBaseService {
    async list(tenantSlug: string, filters?: Record<string, unknown>, options?: InventoryRequestOptions): Promise<InventoryPaginatedResult<StockAdjustment>> {
        return this.requestPaginated<StockAdjustment>({
            method: "GET",
            url: INVENTORY_API.adjustment.list(tenantSlug),
            params: filters,
        }, options);
    }

    async detail(tenantSlug: string, id: string, options?: InventoryRequestOptions): Promise<StockAdjustment> {
        return this.request<StockAdjustment>({
            method: "GET",
            url: INVENTORY_API.adjustment.detail(tenantSlug, id),
        }, options);
    }

    async create(tenantSlug: string, payload: CreateAdjustmentPayload, options?: InventoryRequestOptions): Promise<StockAdjustment> {
        return this.request<StockAdjustment>({
            method: "POST",
            url: INVENTORY_API.adjustment.list(tenantSlug),
            data: payload,
        }, options);
    }

    async approve(tenantSlug: string, id: string, options?: InventoryRequestOptions): Promise<StockAdjustment> {
        return this.request<StockAdjustment>({
            method: "POST",
            url: INVENTORY_API.adjustment.approve(tenantSlug, id),
        }, options);
    }

    async reject(tenantSlug: string, id: string, options?: InventoryRequestOptions): Promise<StockAdjustment> {
        return this.request<StockAdjustment>({
            method: "POST",
            url: INVENTORY_API.adjustment.reject(tenantSlug, id),
        }, options);
    }

    async post(tenantSlug: string, id: string, idempotencyKey: string, options?: InventoryRequestOptions): Promise<StockAdjustment> {
        return this.request<StockAdjustment>({
            method: "POST",
            url: INVENTORY_API.adjustment.post(tenantSlug, id),
            headers: { "Idempotency-Key": idempotencyKey },
        }, options);
    }
}

export const adjustmentService = new AdjustmentService();