import { ACCOUNTS_API } from "@/constants/api/accounts";
import type {
    MFABackupCodesResponse,
    MFADevice,
    MFADeviceListParams,
    MFADeviceRemoveResponse,
    MFADisablePayload,
    MFADisableResponse,
    MFAEnrollConfirmPayload,
    MFAEnrollConfirmResponse,
    MFAEnrollStartPayload,
    MFAEnrollStartResponse,
} from "@/types/accounts";
import { BaseService, type RequestOptions } from "./base.service";

class MFAService extends BaseService<MFADevice, never, never, MFADeviceListParams> {
    constructor() {
        super({ basePath: ACCOUNTS_API.tenant.mfaDevices });
    }

    async listForUser(tenantSlug: string, userId: string, params?: MFADeviceListParams, options: RequestOptions = {}) {
        return this.requestPaginated<MFADevice>(
            { url: ACCOUNTS_API.tenant.userMfaDevices(tenantSlug, userId), method: "GET", params },
            options,
        );
    }

    async enroll(tenantSlug: string, payload: MFAEnrollStartPayload = {}, options: RequestOptions = {}): Promise<MFAEnrollStartResponse> {
        return this.request<MFAEnrollStartResponse>(
            { url: ACCOUNTS_API.tenant.mfaEnroll(tenantSlug), method: "POST", data: payload },
            options,
        );
    }

    async confirm(tenantSlug: string, payload: MFAEnrollConfirmPayload, options: RequestOptions = {}): Promise<MFAEnrollConfirmResponse> {
        return this.request<MFAEnrollConfirmResponse>(
            { url: ACCOUNTS_API.tenant.mfaConfirm(tenantSlug), method: "POST", data: payload },
            options,
        );
    }

    async disable(tenantSlug: string, payload: MFADisablePayload, options: RequestOptions = {}): Promise<MFADisableResponse> {
        return this.request<MFADisableResponse>(
            { url: ACCOUNTS_API.tenant.mfaDisable(tenantSlug), method: "POST", data: payload },
            options,
        );
    }

    async regenerateBackupCodes(tenantSlug: string, options: RequestOptions = {}): Promise<MFABackupCodesResponse> {
        return this.request<MFABackupCodesResponse>(
            { url: ACCOUNTS_API.tenant.mfaRegenerateBackupCodes(tenantSlug), method: "POST" },
            options,
        );
    }

    async removeDevice(tenantSlug: string, deviceId: string, options: RequestOptions = {}): Promise<MFADeviceRemoveResponse> {
        return this.request<MFADeviceRemoveResponse>(
            { url: ACCOUNTS_API.tenant.mfaDeviceDetail(tenantSlug, deviceId), method: "DELETE" },
            options,
        );
    }
}

export const mfaService = new MFAService();