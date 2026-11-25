import { TENANT_ENDPOINTS, tenantEndpoints } from "../../constants/api/tenants";
import type { InvitationTokenDto, TenantInvitation, TenantMembership } from "../../types/tenants";
import { tenantRequest } from "./base.service";

export const listPendingInvitations = (slug: string): Promise<TenantInvitation[]> =>
    tenantRequest<TenantInvitation[]>({
        url: tenantEndpoints(slug).invitations,
        method: "GET",
    });

export const revokeInvitation = (slug: string, invitationId: number): Promise<TenantInvitation> =>
    tenantRequest<TenantInvitation>({
        url: tenantEndpoints(slug).invitationRevoke,
        method: "POST",
        data: { invitation_id: invitationId },
    });

export const acceptInvitation = (payload: InvitationTokenDto): Promise<TenantMembership> =>
    tenantRequest<TenantMembership>({
        url: TENANT_ENDPOINTS.invitationAccept,
        method: "POST",
        data: payload,
    });

export const declineInvitation = (payload: InvitationTokenDto): Promise<TenantInvitation> =>
    tenantRequest<TenantInvitation>({
        url: TENANT_ENDPOINTS.invitationDecline,
        method: "POST",
        data: payload,
    });