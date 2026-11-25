import { PageHeader } from "@/components/tenants/common/PageHeader";
import { PendingInvitationList } from "@/components/tenants/invitations/PendingInvitationList";

export const TenantInvitationsPage = () => {
    return (
        <>
            <PageHeader title="Invitations" description="Pending and historical invitations for this workspace." />
            <PendingInvitationList />
        </>
    );
};