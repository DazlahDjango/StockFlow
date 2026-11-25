import { ACCOUNTS_API } from "@/constants/api/accounts";
import type { Role, RoleCreatePayload, RoleListParams, RoleUpdatePayload } from "@/types/accounts";
import { BaseService } from "./base.service";

class RoleService extends BaseService<Role, RoleCreatePayload, RoleUpdatePayload, RoleListParams> {
    constructor() {
        super({ basePath: ACCOUNTS_API.tenant.roles });
    }
}

export const roleService = new RoleService();