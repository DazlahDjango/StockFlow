import type { PurchaseOrderStatus } from "@/types/procurement";
import { purchaseOrderStatusLabel, statusTone } from "@/utils/procurement";

interface PurchaseOrderStatusBadgeProps {
    status: PurchaseOrderStatus;
    className?: string;
}

export const PurchaseOrderStatusBadge = ({ status, className }: PurchaseOrderStatusBadgeProps) => {
    const tone = statusTone(status);
    return (
        <span className={`proc-badge proc-badge--${tone} ${className ?? ""}`.trim()} data-status={status}>
            {purchaseOrderStatusLabel(status)}
        </span>
    );
};

export default PurchaseOrderStatusBadge;