import type { ApprovalStatus } from "@/types/procurement";
import { approvalStatusLabel, statusTone } from "@/utils/procurement";

interface ApprovalStatusBadgeProps {
    status: ApprovalStatus;
    className?: string;
}

const TONE_ICON: Record<string, string> = {
    pending: "Clock",
    approved: "CheckCircle2",
    rejected: "XCircle",
    escalated: "ArrowUpCircle",
    withdrawn: "Undo2",
    expired: "AlertCircle",
};

export const ApprovalStatusBadge = ({ status, className }: ApprovalStatusBadgeProps) => {
    const tone = statusTone(status);
    return (
        <span className={`proc-badge proc-badge--${tone} ${className ?? ""}`.trim()} data-status={status}>
            {approvalStatusLabel(status)}
        </span>
    );
};

export default ApprovalStatusBadge;