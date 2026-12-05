// frontend/src/components/catalog/attributes/ProductAttributeList.tsx

import type { ProductAttribute } from "@/types/catalog";
import { ProductAttributeCard } from "./ProductAttributeCard";

export interface ProductAttributeListProps {
    attributes: ProductAttribute[];
    onEdit: (attr: ProductAttribute) => void;
    onDelete: (attr: ProductAttribute) => void;
}

export const ProductAttributeList = ({ attributes, onEdit, onDelete }: ProductAttributeListProps) => {
    return (
        <div className="cat-grid-layout">
            {attributes.map((attr) => (
                <ProductAttributeCard
                    key={attr.id}
                    attribute={attr}
                    onEdit={onEdit}
                    onDelete={onDelete}
                />
            ))}
        </div>
    );
};

export default ProductAttributeList;