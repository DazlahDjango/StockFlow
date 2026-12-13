import { type FC } from "react";

interface AvailabilityBadgeProps {
    available: string;
    threshold?: number;
}

export const AvailabilityBadge: FC<AvailabilityBadgeProps> = ({ available, threshold = 0 }) => {
    const value = Number(available);
    const isOutOfStock = value === 0;
    const isLowStock = value > 0 && value <= threshold;

    const statusClass = isOutOfStock ? "inv-badge-danger" : isLowStock ? "inv-badge-warning" : "inv-badge-success";
    const label = isOutOfStock ? "Out of Stock" : isLowStock ? "Low Stock" : "In Stock";

    return (
        <span className={`inv-badge ${statusClass}`}>
            {label}
        </span>
    );
};

export default AvailabilityBadge;