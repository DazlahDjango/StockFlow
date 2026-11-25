import { ACCOUNTS_API } from "@/constants/api/accounts";
import type { UserPreferences, UserPreferencesUpdatePayload } from "@/types/accounts";
import { BaseService, type RequestOptions } from "./base.service";

class PreferencesService extends BaseService<UserPreferences, never, UserPreferencesUpdatePayload> {
    constructor() {
        super({ basePath: ACCOUNTS_API.tenant.mePreferences });
    }

    async getMe(tenantSlug: string, options: RequestOptions = {}): Promise<UserPreferences> {
        return this.request<UserPreferences>({ url: ACCOUNTS_API.tenant.mePreferences(tenantSlug), method: "GET" }, options);
    }

    async updateMe(tenantSlug: string, payload: UserPreferencesUpdatePayload, options: RequestOptions = {}): Promise<UserPreferences> {
        return this.request<UserPreferences>(
            { url: ACCOUNTS_API.tenant.mePreferences(tenantSlug), method: "PATCH", data: payload },
            options,
        );
    }

    async resetToDefaults(tenantSlug: string, options: RequestOptions = {}): Promise<UserPreferences> {
        return this.request<UserPreferences>(
            { url: ACCOUNTS_API.tenant.mePreferencesReset(tenantSlug), method: "POST" },
            options,
        );
    }
}

export const preferencesService = new PreferencesService();