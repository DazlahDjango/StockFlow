// frontend/src/components/suppliers/common/SupplierStatusBadge.tsx

import type { SupplierStatus } from "@/types/suppliers";
import { supplierStatusLabel } from "@/utils/suppliers";

interface SupplierStatusBadgeProps {
    status: SupplierStatus;
    className?: string;
}

const SupplierStatusBadge = ({ status, className = "" }: SupplierStatusBadgeProps) => {
    return (
        <span className={`sup-badge sup-badge--status sup-badge--${status} ${className}`.trim()}>
            {supplierStatusLabel(status)}
        </span>
    );
};

export default SupplierStatusBadge;