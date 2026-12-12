// frontend/src/components/suppliers/common/SupplierTypeBadge.tsx

import type { SupplierType } from "@/types/suppliers";
import { supplierTypeLabel } from "@/utils/suppliers";

interface SupplierTypeBadgeProps {
    type: SupplierType;
    className?: string;
}

const SupplierTypeBadge = ({ type, className = "" }: SupplierTypeBadgeProps) => {
    return (
        <span className={`sup-badge sup-badge--type ${className}`.trim()}>
            {supplierTypeLabel(type)}
        </span>
    );
};

export default SupplierTypeBadge;