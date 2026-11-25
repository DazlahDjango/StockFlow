import { ACCOUNTS_API } from "@/constants/api/accounts";
import { PermissionError } from "@/services/accounts/errors";
import type { Permission, PermissionListParams } from "@/types/accounts";
import { BaseService, type RequestOptions } from "./base.service";

class PermissionService extends BaseService<Permission, never, never, PermissionListParams> {
    constructor() {
        super({ basePath: ACCOUNTS_API.tenant.permissions });
    }

    async create(): Promise<never> {
        throw new PermissionError("Permissions are seeded by the system and cannot be created via the API.", "not_supported");
    }

    async update(): Promise<never> {
        throw new PermissionError("Permissions cannot be modified via the API.", "not_supported");
    }

    async patch(): Promise<never> {
        throw new PermissionError("Permissions cannot be modified via the API.", "not_supported");
    }

    async delete(): Promise<never> {
        throw new PermissionError("Permissions cannot be deleted via the API.", "not_supported");
    }
}

export const permissionService = new PermissionService();