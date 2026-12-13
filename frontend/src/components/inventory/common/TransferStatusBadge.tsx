import { type FC } from "react";
import type { TransferStatus } from "@/types/inventory";

interface TransferStatusBadgeProps {
    status: TransferStatus;
}

export const TransferStatusBadge: FC<TransferStatusBadgeProps> = ({ status }) => {
    const statusMap: Record<TransferStatus, { label: string; className: string }> = {
        draft: { label: "Draft", className: "inv-badge-neutral" },
        pending: { label: "Pending", className: "inv-badge-warning" },
        approved: { label: "Approved", className: "inv-badge-info" },
        in_transit: { label: "In Transit", className: "inv-badge-primary" },
        completed: { label: "Completed", className: "inv-badge-success" },
        cancelled: { label: "Cancelled", className: "inv-badge-danger" },
    };

    const config = statusMap[status] || { label: status, className: "inv-badge-neutral" };

    return <span className={`inv-badge ${config.className}`}>{config.label}</span>;
};

export default TransferStatusBadge;