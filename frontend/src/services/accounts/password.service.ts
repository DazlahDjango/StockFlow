import { ACCOUNTS_API } from "@/constants/api/accounts";
import type {
    AdminPasswordResetPayload,
    AdminPasswordResetResponse,
    PasswordChangePayload,
    PasswordChangeResponse,
    PasswordResetConfirmPayload,
    PasswordResetConfirmResponse,
    PasswordResetRequestPayload,
    PasswordResetRequestResponse,
} from "@/types/accounts";
import { BaseService, type RequestOptions } from "./base.service";

class PasswordService extends BaseService<never> {
    constructor() {
        super({ basePath: () => "" });
    }

    async change(tenantSlug: string, payload: PasswordChangePayload, options: RequestOptions = {}): Promise<PasswordChangeResponse> {
        return this.request<PasswordChangeResponse>(
            { url: ACCOUNTS_API.tenant.passwordChange(tenantSlug), method: "POST", data: payload },
            options,
        );
    }

    async adminReset(tenantSlug: string, userId: string, payload: AdminPasswordResetPayload, options: RequestOptions = {}): Promise<AdminPasswordResetResponse> {
        return this.request<AdminPasswordResetResponse>(
            { url: ACCOUNTS_API.tenant.adminPasswordReset(tenantSlug, userId), method: "POST", data: payload },
            options,
        );
    }

    async requestReset(payload: PasswordResetRequestPayload, options: RequestOptions = {}): Promise<PasswordResetRequestResponse> {
        return this.request<PasswordResetRequestResponse>(
            { url: ACCOUNTS_API.public.passwordResetRequest, method: "POST", data: payload },
            { ...options, skipAuthRefresh: true },
        );
    }

    async confirmReset(payload: PasswordResetConfirmPayload, options: RequestOptions = {}): Promise<PasswordResetConfirmResponse> {
        return this.request<PasswordResetConfirmResponse>(
            { url: ACCOUNTS_API.public.passwordResetConfirm, method: "POST", data: payload },
            { ...options, skipAuthRefresh: true },
        );
    }
}

export const passwordService = new PasswordService();