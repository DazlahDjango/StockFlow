import { type FC } from "react";
import type { CountStatus } from "@/types/inventory";

interface CountStatusBadgeProps {
    status: CountStatus;
}

export const CountStatusBadge: FC<CountStatusBadgeProps> = ({ status }) => {
    const statusMap: Record<CountStatus, { label: string; className: string }> = {
        open: { label: "Open", className: "inv-badge-info" },
        submitted: { label: "Submitted", className: "inv-badge-warning" },
        reviewed: { label: "Reviewed", className: "inv-badge-primary" },
        posted: { label: "Posted", className: "inv-badge-success" },
        cancelled: { label: "Cancelled", className: "inv-badge-danger" },
    };

    const config = statusMap[status] || { label: status, className: "inv-badge-neutral" };

    return <span className={`inv-badge ${config.className}`}>{config.label}</span>;
};

export default CountStatusBadge;