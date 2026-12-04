import type { WarehouseSettings, SettingsUpdatePayload, SettingsSetDefaultLocationPayload, SettingsCustomMapPayload } from "@/types/warehouse";
import { WAREHOUSE_API } from "@/constants/api/warehouse";
import { BaseService, type RequestOptions } from "./base.service";

export class SettingsService extends BaseService {
    async get(slug: string, warehouseId: number | string, options: RequestOptions = {}): Promise<WarehouseSettings> {
        return this.request<WarehouseSettings>({ url: WAREHOUSE_API.settings.detail(slug, warehouseId), method: "GET" }, options);
    }

    async update(slug: string, warehouseId: number | string, payload: SettingsUpdatePayload, options: RequestOptions = {}): Promise<WarehouseSettings> {
        return this.request<WarehouseSettings>({ url: WAREHOUSE_API.settings.detail(slug, warehouseId), method: "PATCH", data: payload }, options);
    }

    async reset(slug: string, warehouseId: number | string, options: RequestOptions = {}): Promise<WarehouseSettings> {
        return this.request<WarehouseSettings>({ url: WAREHOUSE_API.settings.reset(slug, warehouseId), method: "POST" }, options);
    }

    async setDefaultLocation(slug: string, warehouseId: number | string, payload: SettingsSetDefaultLocationPayload, options: RequestOptions = {}): Promise<WarehouseSettings> {
        const data = { [`default_${payload.role}_location`]: payload.location };
        return this.request<WarehouseSettings>({ url: WAREHOUSE_API.settings.detail(slug, warehouseId), method: "PATCH", data }, options);
    }

    async setCustomMap(slug: string, warehouseId: number | string, payload: SettingsCustomMapPayload, options: RequestOptions = {}): Promise<WarehouseSettings> {
        const data = { [payload.field]: payload.mapping };
        return this.request<WarehouseSettings>({ url: WAREHOUSE_API.settings.detail(slug, warehouseId), method: "PATCH", data }, options);
    }
}

export const settingsService = new SettingsService();
export default settingsService;