import { type FC } from "react";
import type { MovementType } from "@/types/inventory";

interface MovementTypeBadgeProps {
    type: MovementType;
}

export const MovementTypeBadge: FC<MovementTypeBadgeProps> = ({ type }) => {
    const typeMap: Record<MovementType, { label: string; className: string }> = {
        receipt: { label: "Receipt", className: "inv-badge-success" },
        issue: { label: "Issue", className: "inv-badge-danger" },
        transfer_out: { label: "Transfer Out", className: "inv-badge-warning" },
        transfer_in: { label: "Transfer In", className: "inv-badge-info" },
        adjustment_in: { label: "Adjustment In", className: "inv-badge-success" },
        adjustment_out: { label: "Adjustment Out", className: "inv-badge-danger" },
        count_variance: { label: "Count Variance", className: "inv-badge-primary" },
        return_in: { label: "Return In", className: "inv-badge-success" },
        return_out: { label: "Return Out", className: "inv-badge-warning" },
        reversal: { label: "Reversal", className: "inv-badge-neutral" },
    };

    const config = typeMap[type] || { label: type, className: "inv-badge-neutral" };

    return <span className={`inv-badge ${config.className}`}>{config.label}</span>;
};

export default MovementTypeBadge;