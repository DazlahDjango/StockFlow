import { CircleCheck, CircleSlash, Ban, Archive } from "lucide-react";
import type { LocationStatus } from "@/types/warehouse";

interface LocationStatusBadgeProps {
    status: LocationStatus;
}

export const LocationStatusBadge = ({ status }: LocationStatusBadgeProps) => {
    const config = {
        active: { label: "Active", icon: CircleCheck, className: "war-badge-success" },
        inactive: { label: "Inactive", icon: CircleSlash, className: "war-badge-muted" },
        blocked: { label: "Blocked", icon: Ban, className: "war-badge-danger" },
        archived: { label: "Archived", icon: Archive, className: "war-badge-neutral" },
    };

    const { label, icon: Icon, className } = config[status] || config.active;

    return (
        <span className={`war-badge ${className}`}>
            <Icon size={14} />
            <span>{label}</span>
        </span>
    );
};

export default LocationStatusBadge;