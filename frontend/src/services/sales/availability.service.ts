// frontend/src/services/sales/availability.service.ts

import { SALES_API } from "@/constants/api/sales";
import type {
    AvailabilityBulkRequest,
    AvailabilityBulkResponse,
    AvailabilityCheckRequest,
    AvailabilityCheckResponse,
    AvailabilitySnapshot,
    InventorySnapshot,
    WarehouseAvailability,
} from "@/types/sales";
import { SalesBaseService, type SalesRequestOptions } from "./base.service";

export class AvailabilityService extends SalesBaseService {
    async product(tenantSlug: string, productId: string, warehouseId?: string, options: SalesRequestOptions = {}): Promise<AvailabilitySnapshot> {
        return this.request<AvailabilitySnapshot>({ url: SALES_API.availabilityProduct(tenantSlug, productId), method: "GET", params: warehouseId ? { warehouse_id: warehouseId } : undefined }, options);
    }

    async warehouse(tenantSlug: string, warehouseId: string, options: SalesRequestOptions = {}): Promise<WarehouseAvailability> {
        return this.request<WarehouseAvailability>({ url: SALES_API.availabilityWarehouse(tenantSlug, warehouseId), method: "GET" }, options);
    }

    async bulk(tenantSlug: string, payload: AvailabilityBulkRequest, options: SalesRequestOptions = {}): Promise<AvailabilityBulkResponse> {
        return this.request<AvailabilityBulkResponse>({ url: SALES_API.availabilityBulk(tenantSlug), method: "POST", data: payload }, options);
    }

    async check(tenantSlug: string, payload: AvailabilityCheckRequest, options: SalesRequestOptions = {}): Promise<AvailabilityCheckResponse> {
        return this.request<AvailabilityCheckResponse>({ url: SALES_API.availabilityCheck(tenantSlug), method: "POST", data: payload }, options);
    }

    async inventorySnapshot(tenantSlug: string, productId: string, warehouseId?: string, options: SalesRequestOptions = {}): Promise<InventorySnapshot> {
        return this.request<InventorySnapshot>({ url: SALES_API.availabilityInventorySnapshot(tenantSlug, productId), method: "GET", params: warehouseId ? { warehouse_id: warehouseId } : undefined }, options);
    }
}

export const availabilityService = new AvailabilityService();