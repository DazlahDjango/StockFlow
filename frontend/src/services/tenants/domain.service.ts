import { tenantEndpoints } from "../../constants/api/tenants";
import type { CreateDomainDto, TenantDomain, VerifyDomainDto } from "../../types/tenants";
import { tenantRequest } from "./base.service";

export const listDomains = (slug: string): Promise<TenantDomain[]> =>
    tenantRequest<TenantDomain[]>({
        url: tenantEndpoints(slug).domains,
        method: "GET",
    });

export const createDomain = (slug: string, payload: CreateDomainDto): Promise<TenantDomain> =>
    tenantRequest<TenantDomain>({
        url: tenantEndpoints(slug).domains,
        method: "POST",
        data: payload,
    });

export const verifyDomain = (slug: string, domainId: number, payload: VerifyDomainDto): Promise<TenantDomain> =>
    tenantRequest<TenantDomain>({
        url: tenantEndpoints(slug).domainVerify(domainId),
        method: "POST",
        data: payload,
    });

export const deleteDomain = (slug: string, domainId: number): Promise<void> =>
    tenantRequest<void>({
        url: tenantEndpoints(slug).domain(domainId),
        method: "DELETE",
    });