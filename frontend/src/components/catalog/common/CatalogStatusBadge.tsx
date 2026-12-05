// frontend/src/components/catalog/common/CatalogStatusBadge.tsx

import { CatalogStatus } from "@/types/catalog";
import { CircleDashed, CircleCheck, CircleMinus, Archive } from "lucide-react";

export interface CatalogStatusBadgeProps {
    status: CatalogStatus;
    className?: string;
}

const statusConfig: Record<CatalogStatus, { label: string; icon: any; className: string }> = {
    [CatalogStatus.DRAFT]: { label: "Draft", icon: CircleDashed, className: "cat-badge-draft" },
    [CatalogStatus.ACTIVE]: { label: "Active", icon: CircleCheck, className: "cat-badge-active" },
    [CatalogStatus.INACTIVE]: { label: "Inactive", icon: CircleMinus, className: "cat-badge-inactive" },
    [CatalogStatus.ARCHIVED]: { label: "Archived", icon: Archive, className: "cat-badge-archived" },
};

export const CatalogStatusBadge = ({ status, className = "" }: CatalogStatusBadgeProps) => {
    const config = statusConfig[status] || statusConfig[CatalogStatus.DRAFT];
    const Icon = config.icon;

    return (
        <span className={`cat-badge ${config.className} ${className}`.trim()}>
            <Icon size={14} />
            {config.label}
        </span>
    );
};

export default CatalogStatusBadge;