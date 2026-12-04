import { TriangleAlert, CircleCheck } from "lucide-react";
import { calculateUtilization } from "@/utils/warehouse/capacity.util";

interface CapacityBadgeProps {
    used: string | number;
    capacity: string | number;
}

export const CapacityBadge = ({ used, capacity }: CapacityBadgeProps) => {
    const ratio = calculateUtilization(used, capacity);

    let config = { label: "Healthy", icon: CircleCheck, className: "war-badge-success" };
    if (ratio >= 90) config = { label: "Critical", icon: TriangleAlert, className: "war-badge-danger" };
    else if (ratio >= 75) config = { label: "High", icon: TriangleAlert, className: "war-badge-warning" };

    const Icon = config.icon;

    return (
        <span className={`war-badge ${config.className}`}>
            <Icon size={14} />
            <span>{ratio.toFixed(1)}% {config.label}</span>
        </span>
    );
};

export default CapacityBadge;