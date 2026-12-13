import { INVENTORY_API } from "@/constants/api/inventory";
import { InventoryBaseService, type InventoryPaginatedResult, type InventoryRequestOptions } from "./base.service";
import type { StockMovement, StockMovementPayload, MovementHistoryEntry, BalanceExplanation } from "@/types/inventory";

export class MovementService extends InventoryBaseService {
    async list(tenantSlug: string, filters?: Record<string, unknown>, options?: InventoryRequestOptions): Promise<InventoryPaginatedResult<StockMovement>> {
        return this.requestPaginated<StockMovement>({
            method: "GET",
            url: INVENTORY_API.movement.list(tenantSlug),
            params: filters,
        }, options);
    }

    async detail(tenantSlug: string, id: string, options?: InventoryRequestOptions): Promise<StockMovement> {
        return this.request<StockMovement>({
            method: "GET",
            url: INVENTORY_API.movement.detail(tenantSlug, id),
        }, options);
    }

    async create(tenantSlug: string, payload: StockMovementPayload, options?: InventoryRequestOptions): Promise<StockMovement> {
        return this.request<StockMovement>({
            method: "POST",
            url: INVENTORY_API.movement.list(tenantSlug),
            data: payload,
            headers: { "Idempotency-Key": payload.idempotency_key },
        }, options);
    }

    async history(tenantSlug: string, filters: { product: string, warehouse?: string, start?: string, end?: string }, options?: InventoryRequestOptions): Promise<MovementHistoryEntry[]> {
        return this.request<MovementHistoryEntry[]>({
            method: "GET",
            url: INVENTORY_API.movement.history(tenantSlug),
            params: filters,
        }, options);
    }

    async explanation(tenantSlug: string, filters: { product: string, warehouse: string }, options?: InventoryRequestOptions): Promise<BalanceExplanation> {
        return this.request<BalanceExplanation>({
            method: "GET",
            url: INVENTORY_API.movement.explanation(tenantSlug),
            params: filters,
        }, options);
    }
}

export const movementService = new MovementService();