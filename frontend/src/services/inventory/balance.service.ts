import { INVENTORY_API } from "@/constants/api/inventory";
import { InventoryBaseService, type InventoryPaginatedResult, type InventoryRequestOptions } from "./base.service";
import type { StockBalance, AvailabilitySnapshot } from "@/types/inventory";

export class BalanceService extends InventoryBaseService {
    async list(tenantSlug: string, filters?: Record<string, unknown>, options?: InventoryRequestOptions): Promise<InventoryPaginatedResult<StockBalance>> {
        return this.requestPaginated<StockBalance>({
            method: "GET",
            url: INVENTORY_API.balance.list(tenantSlug),
            params: filters,
        }, options);
    }

    async detail(tenantSlug: string, id: string, options?: InventoryRequestOptions): Promise<StockBalance> {
        return this.request<StockBalance>({
            method: "GET",
            url: INVENTORY_API.balance.detail(tenantSlug, id),
        }, options);
    }

    async availability(tenantSlug: string, filters: { product: string, warehouse?: string }, options?: InventoryRequestOptions): Promise<AvailabilitySnapshot> {
        return this.request<AvailabilitySnapshot>({
            method: "GET",
            url: INVENTORY_API.balance.availability(tenantSlug),
            params: filters,
        }, options);
    }
}

export const balanceService = new BalanceService();