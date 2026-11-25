import { tenantEndpoints } from "../../constants/api/tenants";
import type { ResetSettingsDto, TenantSettings, UpdateSettingsDto } from "../../types/tenants";
import { tenantRequest } from "./base.service";

export const getSettings = (slug: string): Promise<TenantSettings> =>
    tenantRequest<TenantSettings>({
        url: tenantEndpoints(slug).settings,
        method: "GET",
    });

export const updateSettings = (slug: string, payload: UpdateSettingsDto): Promise<TenantSettings> =>
    tenantRequest<TenantSettings>({
        url: tenantEndpoints(slug).settings,
        method: "PATCH",
        data: payload,
    });

export const resetSettings = (slug: string, payload: ResetSettingsDto = {}): Promise<TenantSettings> =>
    tenantRequest<TenantSettings>({
        url: tenantEndpoints(slug).settingsReset,
        method: "POST",
        data: payload,
    });