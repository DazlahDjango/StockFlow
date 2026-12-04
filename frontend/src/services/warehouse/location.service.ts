import type { Location, LocationCreatePayload, LocationUpdatePayload, LocationTreeResponse, LocationDefaultsResponse } from "@/types/warehouse";
import { WAREHOUSE_API } from "@/constants/api/warehouse";
import { BaseService, type RequestOptions, type PaginatedResult } from "./base.service";

export interface LocationListParams {
    page?: number;
    page_size?: number;
    search?: string;
    status?: string;
    location_type?: string;
    parent?: number | string;
}

export class LocationService extends BaseService {
    async list(slug: string, warehouseId: number | string, params?: LocationListParams, options: RequestOptions = {}): Promise<PaginatedResult<Location>> {
        return this.requestPaginated<Location>({ url: WAREHOUSE_API.location.list(slug, warehouseId), params, method: "GET" }, options);
    }

    async get(slug: string, warehouseId: number | string, id: number | string, options: RequestOptions = {}): Promise<Location> {
        return this.request<Location>({ url: WAREHOUSE_API.location.detail(slug, warehouseId, id), method: "GET" }, options);
    }

    async create(slug: string, warehouseId: number | string, payload: LocationCreatePayload, options: RequestOptions = {}): Promise<Location> {
        return this.request<Location>({ url: WAREHOUSE_API.location.list(slug, warehouseId), method: "POST", data: payload }, options);
    }

    async patch(slug: string, warehouseId: number | string, id: number | string, payload: Partial<LocationUpdatePayload>, options: RequestOptions = {}): Promise<Location> {
        return this.request<Location>({ url: WAREHOUSE_API.location.detail(slug, warehouseId, id), method: "PATCH", data: payload }, options);
    }

    async delete(slug: string, warehouseId: number | string, id: number | string, options: RequestOptions = {}): Promise<void> {
        return this.requestVoid({ url: WAREHOUSE_API.location.detail(slug, warehouseId, id), method: "DELETE" }, options);
    }

    async move(slug: string, warehouseId: number | string, id: number | string, parentId: number | null, options: RequestOptions = {}): Promise<Location> {
        return this.request<Location>({ url: WAREHOUSE_API.location.move(slug, warehouseId, id), method: "POST", data: { parent: parentId } }, options);
    }

    async archive(slug: string, warehouseId: number | string, id: number | string, options: RequestOptions = {}): Promise<Location> {
        return this.request<Location>({ url: WAREHOUSE_API.location.archive(slug, warehouseId, id), method: "POST" }, options);
    }

    async restore(slug: string, warehouseId: number | string, id: number | string, options: RequestOptions = {}): Promise<Location> {
        return this.request<Location>({ url: WAREHOUSE_API.location.restore(slug, warehouseId, id), method: "POST" }, options);
    }

    async setDefault(slug: string, warehouseId: number | string, id: number | string, flag: string, value: boolean, options: RequestOptions = {}): Promise<Location> {
        return this.request<Location>({ url: WAREHOUSE_API.location.setDefault(slug, warehouseId, id), method: "POST", data: { flag, value } }, options);
    }

    async defaults(slug: string, warehouseId: number | string, options: RequestOptions = {}): Promise<LocationDefaultsResponse> {
        return this.request<LocationDefaultsResponse>({ url: WAREHOUSE_API.location.defaults(slug, warehouseId), method: "GET" }, options);
    }

    async tree(slug: string, warehouseId: number | string, options: RequestOptions = {}): Promise<LocationTreeResponse[]> {
        return this.request<LocationTreeResponse[]>({ url: WAREHOUSE_API.location.tree(slug, warehouseId), method: "GET" }, options);
    }
}

export const locationService = new LocationService();
export default locationService;