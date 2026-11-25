import { tenantEndpoints } from "../../constants/api/tenants";
import type { TenantContextResponse } from "../../types/tenants";
import { tenantRequest } from "./base.service";

export const getTenantContext = (slug: string): Promise<TenantContextResponse> =>
    tenantRequest<TenantContextResponse>({
        url: tenantEndpoints(slug).context,
        method: "GET",
    });