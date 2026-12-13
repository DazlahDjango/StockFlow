import { type FC } from "react";
import type { ReservationStatus } from "@/types/inventory";

interface ReservationStatusBadgeProps {
    status: ReservationStatus;
}

export const ReservationStatusBadge: FC<ReservationStatusBadgeProps> = ({ status }) => {
    const statusMap: Record<ReservationStatus, { label: string; className: string }> = {
        active: { label: "Active", className: "inv-badge-success" },
        committed: { label: "Committed", className: "inv-badge-primary" },
        released: { label: "Released", className: "inv-badge-neutral" },
        expired: { label: "Expired", className: "inv-badge-danger" },
    };

    const config = statusMap[status] || { label: status, className: "inv-badge-neutral" };

    return <span className={`inv-badge ${config.className}`}>{config.label}</span>;
};

export default ReservationStatusBadge;