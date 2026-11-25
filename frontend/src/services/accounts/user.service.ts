import { ACCOUNTS_API } from "@/constants/api/accounts";
import type {
    User,
    UserCreatePayload,
    UserCreateResponse,
    UserListParams,
    UserUpdatePayload,
} from "@/types/accounts";
import { BaseService, type PaginatedResult, type RequestOptions } from "./base.service";

class UserService extends BaseService<User, UserCreatePayload, UserUpdatePayload, UserListParams> {
    constructor() {
        super({ basePath: ACCOUNTS_API.tenant.users });
    }

    async getMe(tenantSlug: string, options: RequestOptions = {}): Promise<User> {
        return this.request<User>({ url: ACCOUNTS_API.tenant.me(tenantSlug), method: "GET" }, options);
    }

    async createUser(tenantSlug: string, payload: UserCreatePayload, options: RequestOptions = {}): Promise<UserCreateResponse> {
        return this.request<UserCreateResponse>(
            { url: ACCOUNTS_API.tenant.users(tenantSlug), method: "POST", data: payload },
            options,
        );
    }

    async activate(tenantSlug: string, userId: string, options: RequestOptions = {}): Promise<User> {
        return this.request<User>(
            { url: ACCOUNTS_API.tenant.userActivate(tenantSlug, userId), method: "POST" },
            options,
        );
    }

    async deactivate(tenantSlug: string, userId: string, options: RequestOptions = {}): Promise<User> {
        return this.request<User>(
            { url: ACCOUNTS_API.tenant.userDeactivate(tenantSlug, userId), method: "POST" },
            options,
        );
    }
}

export const userService = new UserService();