import { ACCOUNTS_API } from "@/constants/api/accounts";
import type {
    AvatarRemoveResponse,
    AvatarUploadResponse,
    UserProfile,
    UserProfileUpdatePayload,
} from "@/types/accounts";
import { BaseService, type RequestOptions } from "./base.service";

class ProfileService extends BaseService<UserProfile, never, UserProfileUpdatePayload> {
    constructor() {
        super({ basePath: ACCOUNTS_API.tenant.meProfile });
    }

    async getMe(tenantSlug: string, options: RequestOptions = {}): Promise<UserProfile> {
        return this.request<UserProfile>({ url: ACCOUNTS_API.tenant.meProfile(tenantSlug), method: "GET" }, options);
    }

    async updateMe(tenantSlug: string, payload: UserProfileUpdatePayload, options: RequestOptions = {}): Promise<UserProfile> {
        return this.request<UserProfile>(
            { url: ACCOUNTS_API.tenant.meProfile(tenantSlug), method: "PATCH", data: payload },
            options,
        );
    }

    async deleteMe(tenantSlug: string, options: RequestOptions = {}): Promise<void> {
        return this.requestVoid({ url: ACCOUNTS_API.tenant.meProfile(tenantSlug), method: "DELETE" }, options);
    }

    async uploadAvatar(tenantSlug: string, file: File, options: RequestOptions = {}): Promise<AvatarUploadResponse> {
        const formData = new FormData();
        formData.append("file", file);
        return this.request<AvatarUploadResponse>(
            {
                url: ACCOUNTS_API.tenant.meAvatar(tenantSlug),
                method: "POST",
                data: formData,
                headers: { "Content-Type": "multipart/form-data" },
            },
            options,
        );
    }

    async removeAvatar(tenantSlug: string, options: RequestOptions = {}): Promise<AvatarRemoveResponse> {
        return this.request<AvatarRemoveResponse>({ url: ACCOUNTS_API.tenant.meAvatar(tenantSlug), method: "DELETE" }, options);
    }
}

export const profileService = new ProfileService();