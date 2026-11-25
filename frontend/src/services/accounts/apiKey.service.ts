import { ACCOUNTS_API } from "@/constants/api/accounts";
import type {
    APIKey,
    APIKeyCreatePayload,
    APIKeyCreateResponse,
    APIKeyListParams,
    APIKeyRevokeResponse,
} from "@/types/accounts";
import { BaseService, type RequestOptions } from "./base.service";

class APIKeyService extends BaseService<APIKey, APIKeyCreatePayload, never, APIKeyListParams> {
    constructor() {
        super({ basePath: ACCOUNTS_API.tenant.apiKeys });
    }

    async createKey(tenantSlug: string, payload: APIKeyCreatePayload, options: RequestOptions = {}): Promise<APIKeyCreateResponse> {
        return this.request<APIKeyCreateResponse>(
            { url: ACCOUNTS_API.tenant.apiKeys(tenantSlug), method: "POST", data: payload },
            options,
        );
    }

    async revoke(tenantSlug: string, keyId: string, options: RequestOptions = {}): Promise<APIKeyRevokeResponse> {
        return this.request<APIKeyRevokeResponse>(
            { url: ACCOUNTS_API.tenant.apiKeyDetail(tenantSlug, keyId), method: "DELETE" },
            options,
        );
    }

    async listForUser(tenantSlug: string, userId: string, params?: APIKeyListParams, options: RequestOptions = {}) {
        return this.requestPaginated<APIKey>(
            { url: ACCOUNTS_API.tenant.userApiKeys(tenantSlug, userId), method: "GET", params },
            options,
        );
    }
}

export const apiKeyService = new APIKeyService();