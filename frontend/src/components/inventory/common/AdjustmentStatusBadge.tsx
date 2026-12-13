import { type FC } from "react";
import type { AdjustmentStatus } from "@/types/inventory";

interface AdjustmentStatusBadgeProps {
    status: AdjustmentStatus;
}

export const AdjustmentStatusBadge: FC<AdjustmentStatusBadgeProps> = ({ status }) => {
    const statusMap: Record<AdjustmentStatus, { label: string; className: string }> = {
        draft: { label: "Draft", className: "inv-badge-neutral" },
        pending_approval: { label: "Pending Approval", className: "inv-badge-warning" },
        approved: { label: "Approved", className: "inv-badge-info" },
        posted: { label: "Posted", className: "inv-badge-success" },
        rejected: { label: "Rejected", className: "inv-badge-danger" },
        cancelled: { label: "Cancelled", className: "inv-badge-neutral" },
    };

    const config = statusMap[status] || { label: status, className: "inv-badge-neutral" };

    return <span className={`inv-badge ${config.className}`}>{config.label}</span>;
};

export default AdjustmentStatusBadge;