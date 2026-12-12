import type { PurchaseRequestStatus } from "@/types/procurement";
import { purchaseRequestStatusLabel, statusTone } from "@/utils/procurement";

interface PurchaseRequestStatusBadgeProps {
    status: PurchaseRequestStatus;
    className?: string;
}

export const PurchaseRequestStatusBadge = ({ status, className }: PurchaseRequestStatusBadgeProps) => {
    const tone = statusTone(status);
    return (
        <span className={`proc-badge proc-badge--${tone} ${className ?? ""}`.trim()} data-status={status}>
            {purchaseRequestStatusLabel(status)}
        </span>
    );
};

export default PurchaseRequestStatusBadge;