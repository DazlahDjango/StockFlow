import { CircleCheck, CircleDashed, CircleSlash, TriangleAlert, Archive } from "lucide-react";
import type { WarehouseStatus } from "@/types/warehouse";

interface WarehouseStatusBadgeProps {
    status: WarehouseStatus;
}

export const WarehouseStatusBadge = ({ status }: WarehouseStatusBadgeProps) => {
    const config = {
        active: { label: "Active", icon: CircleCheck, className: "war-badge-success" },
        inactive: { label: "Inactive", icon: CircleDashed, className: "war-badge-muted" },
        suspended: { label: "Suspended", icon: TriangleAlert, className: "war-badge-warning" },
        archived: { label: "Archived", icon: Archive, className: "war-badge-danger" },
        draft: { label: "Draft", icon: CircleSlash, className: "war-badge-neutral" },
    };

    const { label, icon: Icon, className } = config[status] || config.draft;

    return (
        <span className={`war-badge ${className}`}>
            <Icon size={14} />
            <span>{label}</span>
        </span>
    );
};

export default WarehouseStatusBadge;