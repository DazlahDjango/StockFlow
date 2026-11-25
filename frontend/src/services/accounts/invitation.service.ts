import { ACCOUNTS_API } from "@/constants/api/accounts";
import type {
    Invitation,
    InvitationAcceptPayload,
    InvitationAcceptResponse,
    InvitationRevokeResponse,
    InvitationSendPayload,
} from "@/types/accounts";
import { BaseService, type RequestOptions } from "./base.service";

class InvitationService extends BaseService<Invitation> {
    constructor() {
        // The backend does not have a list/detail CRUD route for invitations.
        // We pass an empty base path and explicitly define the action URLs below.
        super({ basePath: () => "" });
    }

    async send(tenantSlug: string, payload: InvitationSendPayload, options: RequestOptions = {}): Promise<Invitation> {
        return this.request<Invitation>(
            { url: ACCOUNTS_API.tenant.invitationSend(tenantSlug), method: "POST", data: payload },
            options,
        );
    }

    async accept(tenantSlug: string, payload: InvitationAcceptPayload, options: RequestOptions = {}): Promise<InvitationAcceptResponse> {
        return this.request<InvitationAcceptResponse>(
            { url: ACCOUNTS_API.tenant.invitationAccept(tenantSlug), method: "POST", data: payload },
            { ...options, skipAuthRefresh: true },
        );
    }

    async revoke(tenantSlug: string, invitationId: string, options: RequestOptions = {}): Promise<InvitationRevokeResponse> {
        return this.request<InvitationRevokeResponse>(
            { url: ACCOUNTS_API.tenant.invitationRevoke(tenantSlug, invitationId), method: "POST" },
            options,
        );
    }
}

export const invitationService = new InvitationService();