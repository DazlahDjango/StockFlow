import { ACCOUNTS_API } from "@/constants/api/accounts";
import type {
    Session,
    SessionListParams,
    SessionRevokeAllPayload,
    SessionRevokeAllResponse,
    SessionRevokeResponse,
} from "@/types/accounts";
import { BaseService, type RequestOptions } from "./base.service";

class SessionService extends BaseService<Session, never, never, SessionListParams> {
    constructor() {
        super({ basePath: ACCOUNTS_API.tenant.sessions });
    }

    async listForUser(tenantSlug: string, userId: string, params?: SessionListParams, options: RequestOptions = {}) {
        return this.requestPaginated<Session>(
            { url: ACCOUNTS_API.tenant.userSessions(tenantSlug, userId), method: "GET", params },
            options,
        );
    }

    async getForUser(tenantSlug: string, userId: string, sessionId: string, options: RequestOptions = {}): Promise<Session> {
        return this.request<Session>(
            { url: ACCOUNTS_API.tenant.userSessionDetail(tenantSlug, userId, sessionId), method: "GET" },
            options,
        );
    }

    async revoke(tenantSlug: string, sessionId: string, options: RequestOptions = {}): Promise<SessionRevokeResponse> {
        return this.request<SessionRevokeResponse>(
            { url: ACCOUNTS_API.tenant.sessionDetail(tenantSlug, sessionId), method: "DELETE" },
            options,
        );
    }

    async revokeAllMine(tenantSlug: string, payload: SessionRevokeAllPayload = {}, options: RequestOptions = {}): Promise<SessionRevokeAllResponse> {
        return this.request<SessionRevokeAllResponse>(
            { url: ACCOUNTS_API.tenant.meSessionsRevokeAll(tenantSlug), method: "POST", data: payload },
            options,
        );
    }
}

export const sessionService = new SessionService();