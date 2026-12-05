// frontend/src/components/catalog/common/LifecycleBadge.tsx

import { ProductLifecycleStage, VariantStatus } from "@/types/catalog";

export interface LifecycleBadgeProps {
    stage: ProductLifecycleStage | VariantStatus | string;
    className?: string;
}

const getLifecycleStyle = (stage: string) => {
    switch (stage.toLowerCase()) {
        case "new":
        case "draft":
            return "cat-text-info";
        case "active":
            return "cat-text-success";
        case "discontinued":
        case "inactive":
            return "cat-text-warning";
        case "obsolete":
            return "cat-text-danger";
        default:
            return "cat-text-muted";
    }
};

const formatStage = (stage: string) => {
    return stage.replace(/_/g, " ").replace(/\b\w/g, (l) => l.toUpperCase());
};

export const LifecycleBadge = ({ stage, className = "" }: LifecycleBadgeProps) => {
    if (!stage) return null;
    const colorClass = getLifecycleStyle(stage);

    return (
        <span className={`cat-lifecycle-badge ${colorClass} ${className}`.trim()}>
            <span className="cat-lifecycle-dot" />
            {formatStage(stage)}
        </span>
    );
};

export default LifecycleBadge;