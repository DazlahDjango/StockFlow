import { formatOutstanding } from "@/utils/procurement";

interface OutstandingQuantityBadgeProps {
    quantity: number | string | null | undefined;
    className?: string;
}

export const OutstandingQuantityBadge = ({ quantity, className }: OutstandingQuantityBadgeProps) => {
    const numeric = typeof quantity === "string" ? Number(quantity) : quantity ?? 0;
    const value = Number.isFinite(numeric) ? (numeric as number) : 0;
    const tone = value <= 0 ? "success" : "warning";
    return (
        <span className={`proc-badge proc-badge--${tone} proc-badge--mono ${className ?? ""}`.trim()} data-outstanding={value}>
            {formatOutstanding(value)}
        </span>
    );
};

export default OutstandingQuantityBadge;