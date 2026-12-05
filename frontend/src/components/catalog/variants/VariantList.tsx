// frontend/src/components/catalog/variants/VariantList.tsx

import type { ProductVariant } from "@/types/catalog";
import { VariantCard } from "./VariantCard";

export interface VariantListProps {
    variants: ProductVariant[];
    onEdit: (variant: ProductVariant) => void;
    onDelete: (variant: ProductVariant) => void;
    onArchive: (variant: ProductVariant) => void;
}

export const VariantList = ({ variants, onEdit, onDelete, onArchive }: VariantListProps) => {
    return (
        <div className="cat-grid-layout">
            {variants.map((variant) => (
                <VariantCard
                    key={variant.id}
                    variant={variant}
                    onEdit={onEdit}
                    onDelete={onDelete}
                    onArchive={onArchive}
                />
            ))}
        </div>
    );
};

export default VariantList;