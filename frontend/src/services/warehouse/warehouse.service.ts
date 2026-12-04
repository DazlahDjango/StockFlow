import type { Warehouse, WarehouseCreatePayload, WarehouseUpdatePayload } from "@/types/warehouse";
import { WAREHOUSE_API } from "@/constants/api/warehouse";
import { BaseService, type RequestOptions, type PaginatedResult } from "./base.service";

export interface WarehouseListParams {
    page?: number;
    page_size?: number;
    search?: string;
    status?: string;
    warehouse_type?: string;
    visibility?: string;
    is_default?: boolean;
    ordering?: string;
}

export class WarehouseService extends BaseService {
    async list(slug: string, params?: WarehouseListParams, options: RequestOptions = {}): Promise<PaginatedResult<Warehouse>> {
        return this.requestPaginated<Warehouse>({ url: WAREHOUSE_API.warehouse.list(slug), params, method: "GET" }, options);
    }

    async listAll(slug: string, params?: WarehouseListParams, options: RequestOptions = {}): Promise<Warehouse[]> {
        const accumulated: Warehouse[] = [];
        let page = 1;
        const maxPages = 100;
        while (page <= maxPages) {
            const result = await this.list(slug, { ...params, page }, options);
            accumulated.push(...result.items);
            if (!result.pagination.next || (result.pagination.page !== undefined && result.pagination.total_pages !== undefined && result.pagination.page >= result.pagination.total_pages)) {
                break;
            }
            page++;
        }
        return accumulated;
    }

    async get(slug: string, id: number | string, options: RequestOptions = {}): Promise<Warehouse> {
        return this.request<Warehouse>({ url: WAREHOUSE_API.warehouse.detail(slug, id), method: "GET" }, options);
    }

    async create(slug: string, payload: WarehouseCreatePayload, options: RequestOptions = {}): Promise<Warehouse> {
        return this.request<Warehouse>({ url: WAREHOUSE_API.warehouse.list(slug), method: "POST", data: payload }, options);
    }

    async update(slug: string, id: number | string, payload: WarehouseUpdatePayload, options: RequestOptions = {}): Promise<Warehouse> {
        return this.request<Warehouse>({ url: WAREHOUSE_API.warehouse.detail(slug, id), method: "PUT", data: payload }, options);
    }

    async patch(slug: string, id: number | string, payload: Partial<WarehouseUpdatePayload>, options: RequestOptions = {}): Promise<Warehouse> {
        return this.request<Warehouse>({ url: WAREHOUSE_API.warehouse.detail(slug, id), method: "PATCH", data: payload }, options);
    }

    async delete(slug: string, id: number | string, options: RequestOptions = {}): Promise<void> {
        return this.requestVoid({ url: WAREHOUSE_API.warehouse.detail(slug, id), method: "DELETE" }, options);
    }

    async activate(slug: string, id: number | string, options: RequestOptions = {}): Promise<Warehouse> {
        return this.request<Warehouse>({ url: WAREHOUSE_API.warehouse.activate(slug, id), method: "POST" }, options);
    }

    async deactivate(slug: string, id: number | string, options: RequestOptions = {}): Promise<Warehouse> {
        return this.request<Warehouse>({ url: WAREHOUSE_API.warehouse.deactivate(slug, id), method: "POST" }, options);
    }

    async suspend(slug: string, id: number | string, options: RequestOptions = {}): Promise<Warehouse> {
        return this.request<Warehouse>({ url: WAREHOUSE_API.warehouse.suspend(slug, id), method: "POST" }, options);
    }

    async resume(slug: string, id: number | string, options: RequestOptions = {}): Promise<Warehouse> {
        return this.request<Warehouse>({ url: WAREHOUSE_API.warehouse.resume(slug, id), method: "POST" }, options);
    }

    async archive(slug: string, id: number | string, reason = "", options: RequestOptions = {}): Promise<Warehouse> {
        return this.request<Warehouse>({ url: WAREHOUSE_API.warehouse.archive(slug, id), method: "POST", data: { reason } }, options);
    }

    async restore(slug: string, id: number | string, options: RequestOptions = {}): Promise<Warehouse> {
        return this.request<Warehouse>({ url: WAREHOUSE_API.warehouse.restore(slug, id), method: "POST" }, options);
    }

    async setDefault(slug: string, id: number | string, options: RequestOptions = {}): Promise<Warehouse> {
        return this.request<Warehouse>({ url: WAREHOUSE_API.warehouse.setDefault(slug, id), method: "POST" }, options);
    }

    async unsetDefault(slug: string, id: number | string, options: RequestOptions = {}): Promise<Warehouse> {
        return this.request<Warehouse>({ url: WAREHOUSE_API.warehouse.unsetDefault(slug, id), method: "POST" }, options);
    }
}

export const warehouseService = new WarehouseService();
export default warehouseService;