import { INVENTORY_API } from "@/constants/api/inventory";
import { InventoryBaseService, type InventoryRequestOptions } from "./base.service";
import type { AvailabilitySnapshot } from "@/types/inventory";

export class QueryService extends InventoryBaseService {
    async lookup(tenantSlug: string, filters: { product: string, warehouse?: string }, options?: InventoryRequestOptions): Promise<AvailabilitySnapshot> {
        return this.request<AvailabilitySnapshot>({
            method: "GET",
            url: INVENTORY_API.movement.lookup(tenantSlug),
            params: filters,
        }, options);
    }
}

export const queryService = new QueryService();