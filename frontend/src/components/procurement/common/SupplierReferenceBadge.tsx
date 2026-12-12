import type { SupplierOrderReferenceStatus } from "@/types/procurement";
import { statusTone, supplierReferenceStatusLabel } from "@/utils/procurement";

interface SupplierReferenceBadgeProps {
    status: SupplierOrderReferenceStatus;
    reference?: string;
    className?: string;
}

export const SupplierReferenceBadge = ({ status, reference, className }: SupplierReferenceBadgeProps) => {
    const tone = statusTone(status);
    return (
        <span className={`proc-badge proc-badge--${tone} ${className ?? ""}`.trim()} data-status={status} title={reference ?? supplierReferenceStatusLabel(status)}>
            {supplierReferenceStatusLabel(status)}
        </span>
    );
};

export default SupplierReferenceBadge;