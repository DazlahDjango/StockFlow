import type { ApprovalStatus } from "@/types/procurement";
import { approvalStatusLabel, statusTone } from "@/utils/procurement";

interface ApprovalStatusBadgeProps {
    status: ApprovalStatus;
    className?: string;
}

export const ApprovalStatusBadge = ({ status, className }: ApprovalStatusBadgeProps) => {
    const tone = statusTone(status);
    return (
        <span className={`proc-badge proc-badge--${tone} ${className ?? ""}`.trim()} data-status={status}>
            {approvalStatusLabel(status)}
        </span>
    );
};

export default ApprovalStatusBadge;