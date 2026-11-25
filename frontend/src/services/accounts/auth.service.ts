import { ACCOUNTS_API } from "@/constants/api/accounts";
import type {
    AuthTokens,
    LockoutCheckPayload,
    LockoutCheckResponse,
    LoginPayload,
    LoginResponse,
    LogoutPayload,
    LogoutResponse,
    MfaVerifyPayload,
    MfaVerifyResponse,
    RefreshPayload,
    RefreshResponse,
} from "@/types/accounts";
import { BaseService, type RequestOptions } from "./base.service";

class AuthService extends BaseService<never> {
    constructor() {
        super({ basePath: () => "" });
    }

    async login(tenantSlug: string, payload: LoginPayload, options: RequestOptions = {}): Promise<LoginResponse> {
        return this.request<LoginResponse>(
            { url: ACCOUNTS_API.tenant.login(tenantSlug), method: "POST", data: payload },
            { ...options, skipAuthRefresh: true },
        );
    }

    async verifyMfa(tenantSlug: string, payload: MfaVerifyPayload, options: RequestOptions = {}): Promise<MfaVerifyResponse> {
        return this.request<MfaVerifyResponse>(
            { url: ACCOUNTS_API.tenant.mfaVerify(tenantSlug), method: "POST", data: payload },
            { ...options, skipAuthRefresh: true },
        );
    }

    async refresh(tenantSlug: string, payload: RefreshPayload, options: RequestOptions = {}): Promise<RefreshResponse> {
        return this.request<RefreshResponse>(
            { url: ACCOUNTS_API.tenant.refresh(tenantSlug), method: "POST", data: payload },
            { ...options, skipAuthRefresh: true },
        );
    }

    async logout(tenantSlug: string, payload: LogoutPayload = {}, options: RequestOptions = {}): Promise<LogoutResponse> {
        return this.request<LogoutResponse>(
            { url: ACCOUNTS_API.tenant.logout(tenantSlug), method: "POST", data: payload },
            options,
        );
    }

    async checkLockout(tenantSlug: string, payload: LockoutCheckPayload, options: RequestOptions = {}): Promise<LockoutCheckResponse> {
        return this.request<LockoutCheckResponse>(
            { url: ACCOUNTS_API.tenant.lockoutCheck(tenantSlug), method: "POST", data: payload },
            options,
        );
    }
}

export const authService = new AuthService();