// frontend/src/components/suppliers/common/SupplierRiskBadge.tsx

import type { SupplierRiskLevel } from "@/types/suppliers";
import { supplierRiskLabel } from "@/utils/suppliers";

interface SupplierRiskBadgeProps {
    risk: SupplierRiskLevel;
    className?: string;
}

const SupplierRiskBadge = ({ risk, className = "" }: SupplierRiskBadgeProps) => {
    return (
        <span className={`sup-badge sup-badge--risk sup-badge--${risk} ${className}`.trim()}>
            {supplierRiskLabel(risk)}
        </span>
    );
};

export default SupplierRiskBadge;