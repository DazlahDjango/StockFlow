// frontend/src/services/suppliers/setting.service.ts

import { BaseService, type RequestOptions } from "./base.service";
import { SUPPLIERS_API } from "@/constants/api/suppliers";
import type { SupplierSetting, SupplierSettingDetailResponse, SupplierSettingKey, SupplierSettingUpdatePayload, SupplierSettingBulkUpdatePayload } from "@/types/suppliers";

export class SettingService extends BaseService {
    async list(tenantSlug: string, options?: RequestOptions): Promise<SupplierSetting[]> {
        return this.request<SupplierSetting[]>({
            url: SUPPLIERS_API.setting.list(tenantSlug),
            method: "GET",
        }, options);
    }

    async get(tenantSlug: string, key: SupplierSettingKey, options?: RequestOptions): Promise<SupplierSettingDetailResponse> {
        return this.request<SupplierSettingDetailResponse>({
            url: SUPPLIERS_API.setting.detail(tenantSlug, key),
            method: "GET",
        }, options);
    }

    async setValue(tenantSlug: string, key: SupplierSettingKey, payload: SupplierSettingUpdatePayload, options?: RequestOptions): Promise<SupplierSetting> {
        return this.request<SupplierSetting>({
            url: SUPPLIERS_API.setting.setValue(tenantSlug, key),
            method: "POST",
            data: payload,
        }, options);
    }

    async resetValue(tenantSlug: string, key: SupplierSettingKey, options?: RequestOptions): Promise<SupplierSetting> {
        return this.request<SupplierSetting>({
            url: SUPPLIERS_API.setting.resetValue(tenantSlug, key),
            method: "POST",
        }, options);
    }

    async bulkSet(tenantSlug: string, payload: SupplierSettingBulkUpdatePayload, options?: RequestOptions): Promise<SupplierSetting[]> {
        return this.request<SupplierSetting[]>({
            url: SUPPLIERS_API.setting.bulkSet(tenantSlug),
            method: "POST",
            data: payload,
        }, options);
    }

    async resetAll(tenantSlug: string, options?: RequestOptions): Promise<SupplierSetting[]> {
        return this.request<SupplierSetting[]>({
            url: SUPPLIERS_API.setting.resetAll(tenantSlug),
            method: "POST",
        }, options);
    }

    async ensureDefaults(tenantSlug: string, options?: RequestOptions): Promise<SupplierSetting[]> {
        return this.request<SupplierSetting[]>({
            url: SUPPLIERS_API.setting.ensureDefaults(tenantSlug),
            method: "POST",
        }, options);
    }
}

export const settingService = new SettingService();