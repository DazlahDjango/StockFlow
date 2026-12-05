// frontend/src/components/catalog/products/ProductGrid.tsx

import type { Product } from "@/types/catalog";
import { ProductCard } from "./ProductCard";

export interface ProductGridProps {
    products: Product[];
    onView: (product: Product) => void;
    onEdit: (product: Product) => void;
    onDelete: (product: Product) => void;
}

export const ProductGrid = ({ products, onView, onEdit, onDelete }: ProductGridProps) => {
    return (
        <div className="cat-grid-layout">
            {products.map((product) => (
                <ProductCard
                    key={product.id}
                    product={product}
                    onView={onView}
                    onEdit={onEdit}
                    onDelete={onDelete}
                />
            ))}
        </div>
    );
};

export default ProductGrid;