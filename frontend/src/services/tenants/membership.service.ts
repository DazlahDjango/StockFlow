import { tenantEndpoints } from "../../constants/api/tenants";
import type { ChangeMemberRoleDto, InviteMemberDto, TenantInvitation, TenantMembership } from "../../types/tenants";
import { tenantRequest } from "./base.service";

export const listMembers = (slug: string): Promise<TenantMembership[]> =>
    tenantRequest<TenantMembership[]>({
        url: tenantEndpoints(slug).members,
        method: "GET",
    });

export const inviteMember = (slug: string, payload: InviteMemberDto): Promise<TenantInvitation> =>
    tenantRequest<TenantInvitation>({
        url: tenantEndpoints(slug).members,
        method: "POST",
        data: payload,
    });

export const getMember = (slug: string, membershipId: number): Promise<TenantMembership> =>
    tenantRequest<TenantMembership>({
        url: tenantEndpoints(slug).member(membershipId),
        method: "GET",
    });

export const removeMember = (slug: string, membershipId: number): Promise<void> =>
    tenantRequest<void>({
        url: tenantEndpoints(slug).member(membershipId),
        method: "DELETE",
    });

export const changeMemberRole = (slug: string, membershipId: number, payload: ChangeMemberRoleDto): Promise<TenantMembership> =>
    tenantRequest<TenantMembership>({
        url: tenantEndpoints(slug).memberRole(membershipId),
        method: "PATCH",
        data: payload,
    });

export const suspendMember = (slug: string, membershipId: number): Promise<TenantMembership> =>
    tenantRequest<TenantMembership>({
        url: tenantEndpoints(slug).memberSuspend(membershipId),
        method: "POST",
    });

export const reactivateMember = (slug: string, membershipId: number): Promise<TenantMembership> =>
    tenantRequest<TenantMembership>({
        url: tenantEndpoints(slug).memberReactivate(membershipId),
        method: "POST",
    });