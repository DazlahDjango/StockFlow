import { useState } from "react";
import { PageHeader } from "@/components/tenants/common/PageHeader";
import { RequirePermission } from "@/components/tenants/common/RequirePermission";
import { MemberList } from "@/components/tenants/members/MemberList";
import { InviteMemberDialog } from "@/components/tenants/members/InviteMemberDialog";
import { TenantTransferOwnershipDialog } from "@/components/tenants/tenant/TenantTransferOwnershipDialog";

export const TenantMembersPage = () => {
    const [inviteOpen, setInviteOpen] = useState(false);
    const [transferOpen, setTransferOpen] = useState(false);
    return (
        <>
            <PageHeader
                title="Members"
                description="Manage who can access this workspace and what they can do."
                actions={<RequirePermission permission="tenant.transfer_ownership"><button type="button" className="sf-button sf-button--secondary" onClick={() => setTransferOpen(true)}>Transfer ownership</button></RequirePermission>}
            />
            <MemberList onInvite={() => setInviteOpen(true)} />
            <InviteMemberDialog open={inviteOpen} onClose={() => setInviteOpen(false)} />
            <TenantTransferOwnershipDialog open={transferOpen} onClose={() => setTransferOpen(false)} />
        </>
    );
};