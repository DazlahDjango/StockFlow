// frontend/src/components/catalog/common/ProductTypeBadge.tsx

import { ProductType } from "@/types/catalog";
import { Package, Wrench, Cloud, Boxes } from "lucide-react";

export interface ProductTypeBadgeProps {
    type: ProductType;
    className?: string;
}

const typeConfig: Record<ProductType, { label: string; icon: any }> = {
    [ProductType.GOODS]: { label: "Goods", icon: Package },
    [ProductType.SERVICE]: { label: "Service", icon: Wrench },
    [ProductType.DIGITAL]: { label: "Digital", icon: Cloud },
    [ProductType.BUNDLE]: { label: "Bundle", icon: Boxes },
};

export const ProductTypeBadge = ({ type, className = "" }: ProductTypeBadgeProps) => {
    const config = typeConfig[type] || typeConfig[ProductType.GOODS];
    const Icon = config.icon;

    return (
        <span className={`cat-badge cat-badge-outline ${className}`.trim()}>
            <Icon size={14} className="cat-text-muted" />
            {config.label}
        </span>
    );
};

export default ProductTypeBadge;