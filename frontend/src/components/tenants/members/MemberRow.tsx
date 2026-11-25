import { useCallback } from "react";
import type { TenantMembership } from "@/types/tenants";
import { RoleBadge } from "../common/RoleBadge";
import { StatusBadge } from "../common/StatusBadge";
import { MemberActionsMenu } from "./MemberActionsMenu";

type MemberRowProps = {
    member: TenantMembership;
};

export const MemberRow = ({ member }: MemberRowProps) => {
    const onOpen = useCallback(() => undefined, []);
    return (
        <li className="sf-member-row">
            <button type="button" className="sf-member-row__main" onClick={onOpen}>
                <span className="sf-avatar" aria-hidden="true">{member.user_full_name.slice(0, 2).toUpperCase()}</span>
                <span className="sf-member-row__text">
                    <span className="sf-member-row__name">{member.user_full_name}</span>
                    <span className="sf-member-row__email">{member.user_email}</span>
                </span>
            </button>
            <div className="sf-member-row__meta">
                <RoleBadge role={member.role} />
                <StatusBadge status={member.status} />
                <MemberActionsMenu member={member} />
            </div>
        </li>
    );
};