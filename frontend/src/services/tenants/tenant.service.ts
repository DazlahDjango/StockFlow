import { TENANT_ENDPOINTS, tenantEndpoints } from "../../constants/api/tenants";
import type { CreateTenantDto, Tenant, TransferOwnershipDto, UpdateTenantDto } from "../../types/tenants";
import { tenantRequest } from "./base.service";

export const listTenants = (): Promise<Tenant[]> =>
    tenantRequest<Tenant[]>({
        url: TENANT_ENDPOINTS.listCreate,
        method: "GET",
    });

export const createTenant = (payload: CreateTenantDto): Promise<Tenant> =>
    tenantRequest<Tenant>({
        url: TENANT_ENDPOINTS.listCreate,
        method: "POST",
        data: payload,
    });

export const getTenant = (slug: string): Promise<Tenant> =>
    tenantRequest<Tenant>({
        url: tenantEndpoints(slug).detail,
        method: "GET",
    });

export const updateTenant = (slug: string, payload: UpdateTenantDto): Promise<Tenant> =>
    tenantRequest<Tenant>({
        url: tenantEndpoints(slug).detail,
        method: "PATCH",
        data: payload,
    });

export const activateTenant = (slug: string): Promise<Tenant> =>
    tenantRequest<Tenant>({
        url: tenantEndpoints(slug).activate,
        method: "POST",
    });

export const suspendTenant = (slug: string): Promise<Tenant> =>
    tenantRequest<Tenant>({
        url: tenantEndpoints(slug).suspend,
        method: "POST",
    });

export const archiveTenant = (slug: string): Promise<Tenant> =>
    tenantRequest<Tenant>({
        url: tenantEndpoints(slug).archive,
        method: "POST",
    });

export const transferOwnership = (slug: string, payload: TransferOwnershipDto): Promise<Tenant> =>
    tenantRequest<Tenant>({
        url: tenantEndpoints(slug).transferOwnership,
        method: "POST",
        data: payload,
    });