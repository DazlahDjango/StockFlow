import type { Capacity, CapacityCreatePayload, CapacityUpdateLimitPayload, CapacityUtilization } from "@/types/warehouse";
import { WAREHOUSE_API } from "@/constants/api/warehouse";
import { BaseService, type RequestOptions, type PaginatedResult } from "./base.service";

export interface CapacityListParams {
    page?: number;
    page_size?: number;
    location?: number | string;
    unit?: string;
    is_enabled?: boolean;
}

export class CapacityService extends BaseService {
    async list(slug: string, warehouseId: number | string, params?: CapacityListParams, options: RequestOptions = {}): Promise<PaginatedResult<Capacity>> {
        return this.requestPaginated<Capacity>({ url: WAREHOUSE_API.capacity.list(slug, warehouseId), params, method: "GET" }, options);
    }

    async get(slug: string, warehouseId: number | string, id: number | string, options: RequestOptions = {}): Promise<Capacity> {
        return this.request<Capacity>({ url: WAREHOUSE_API.capacity.detail(slug, warehouseId, id), method: "GET" }, options);
    }

    async create(slug: string, warehouseId: number | string, payload: CapacityCreatePayload, options: RequestOptions = {}): Promise<Capacity> {
        return this.request<Capacity>({ url: WAREHOUSE_API.capacity.list(slug, warehouseId), method: "POST", data: payload }, options);
    }

    async delete(slug: string, warehouseId: number | string, id: number | string, options: RequestOptions = {}): Promise<void> {
        return this.requestVoid({ url: WAREHOUSE_API.capacity.detail(slug, warehouseId, id), method: "DELETE" }, options);
    }

    async updateLimit(slug: string, warehouseId: number | string, id: number | string, payload: CapacityUpdateLimitPayload, options: RequestOptions = {}): Promise<Capacity> {
        return this.request<Capacity>({ url: WAREHOUSE_API.capacity.updateLimit(slug, warehouseId, id), method: "POST", data: payload }, options);
    }

    async enable(slug: string, warehouseId: number | string, id: number | string, options: RequestOptions = {}): Promise<Capacity> {
        return this.request<Capacity>({ url: WAREHOUSE_API.capacity.enable(slug, warehouseId, id), method: "POST" }, options);
    }

    async disable(slug: string, warehouseId: number | string, id: number | string, options: RequestOptions = {}): Promise<Capacity> {
        return this.request<Capacity>({ url: WAREHOUSE_API.capacity.disable(slug, warehouseId, id), method: "POST" }, options);
    }

    async reserve(slug: string, warehouseId: number | string, id: number | string, requested: string | number, options: RequestOptions = {}): Promise<void> {
        return this.requestVoid({ url: WAREHOUSE_API.capacity.reserve(slug, warehouseId, id), method: "POST", data: { requested } }, options);
    }

    async release(slug: string, warehouseId: number | string, id: number | string, requested: string | number, options: RequestOptions = {}): Promise<void> {
        return this.requestVoid({ url: WAREHOUSE_API.capacity.release(slug, warehouseId, id), method: "POST", data: { requested } }, options);
    }

    async utilization(slug: string, warehouseId: number | string, options: RequestOptions = {}): Promise<CapacityUtilization[]> {
        return this.request<CapacityUtilization[]>({ url: WAREHOUSE_API.capacity.utilization(slug, warehouseId), method: "GET" }, options);
    }
}

export const capacityService = new CapacityService();
export default capacityService;