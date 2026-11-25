import { ACCOUNTS_API } from "@/constants/api/accounts";
import type {
    EmailVerificationConfirmPayload,
    EmailVerificationConfirmResponse,
    EmailVerificationResendPayload,
    EmailVerificationResendResponse,
} from "@/types/accounts";
import { BaseService, type RequestOptions } from "./base.service";

class EmailVerificationService extends BaseService<never> {
    constructor() {
        super({ basePath: () => "" });
    }

    async confirm(payload: EmailVerificationConfirmPayload, options: RequestOptions = {}): Promise<EmailVerificationConfirmResponse> {
        return this.request<EmailVerificationConfirmResponse>(
            { url: ACCOUNTS_API.public.emailVerifyConfirm, method: "POST", data: payload },
            { ...options, skipAuthRefresh: true },
        );
    }

    async resend(payload: EmailVerificationResendPayload, options: RequestOptions = {}): Promise<EmailVerificationResendResponse> {
        return this.request<EmailVerificationResendResponse>(
            { url: ACCOUNTS_API.public.emailVerifyResend, method: "POST", data: payload },
            { ...options, skipAuthRefresh: true },
        );
    }
}

export const emailVerificationService = new EmailVerificationService();