import { INVENTORY_API } from "@/constants/api/inventory";
import { InventoryBaseService, type InventoryPaginatedResult, type InventoryRequestOptions } from "./base.service";
import type { StockMovementReason, CreateStockMovementReasonPayload, UpdateStockMovementReasonPayload } from "@/types/inventory";

export class ReasonService extends InventoryBaseService {
    async list(tenantSlug: string, filters?: Record<string, unknown>, options?: InventoryRequestOptions): Promise<InventoryPaginatedResult<StockMovementReason>> {
        return this.requestPaginated<StockMovementReason>({
            method: "GET",
            url: INVENTORY_API.reason.list(tenantSlug),
            params: filters,
        }, options);
    }

    async detail(tenantSlug: string, id: string, options?: InventoryRequestOptions): Promise<StockMovementReason> {
        return this.request<StockMovementReason>({
            method: "GET",
            url: INVENTORY_API.reason.detail(tenantSlug, id),
        }, options);
    }

    async create(tenantSlug: string, payload: CreateStockMovementReasonPayload, options?: InventoryRequestOptions): Promise<StockMovementReason> {
        return this.request<StockMovementReason>({
            method: "POST",
            url: INVENTORY_API.reason.list(tenantSlug),
            data: payload,
        }, options);
    }

    async update(tenantSlug: string, id: string, payload: UpdateStockMovementReasonPayload, options?: InventoryRequestOptions): Promise<StockMovementReason> {
        return this.request<StockMovementReason>({
            method: "PATCH",
            url: INVENTORY_API.reason.detail(tenantSlug, id),
            data: payload,
        }, options);
    }

    async destroy(tenantSlug: string, id: string, options?: InventoryRequestOptions): Promise<void> {
        return this.requestVoid({
            method: "DELETE",
            url: INVENTORY_API.reason.detail(tenantSlug, id),
        }, options);
    }

    async activate(tenantSlug: string, id: string, options?: InventoryRequestOptions): Promise<StockMovementReason> {
        return this.request<StockMovementReason>({
            method: "POST",
            url: INVENTORY_API.reason.activate(tenantSlug, id),
        }, options);
    }

    async deactivate(tenantSlug: string, id: string, options?: InventoryRequestOptions): Promise<StockMovementReason> {
        return this.request<StockMovementReason>({
            method: "POST",
            url: INVENTORY_API.reason.deactivate(tenantSlug, id),
        }, options);
    }
}

export const reasonService = new ReasonService();