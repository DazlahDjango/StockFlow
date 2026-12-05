// frontend/src/components/catalog/products/ProductList.tsx

import type { Product } from "@/types/catalog";
import { ProductGrid } from "./ProductGrid";
import { ProductTable } from "./ProductTable";
import { CatalogEmptyState } from "../common";
import { PackageOpen } from "lucide-react";

export interface ProductListProps {
    products: Product[];
    viewMode: "grid" | "table";
    onView: (product: Product) => void;
    onEdit: (product: Product) => void;
    onDelete: (product: Product) => void;
}

export const ProductList = ({ products, viewMode, onView, onEdit, onDelete }: ProductListProps) => {
    if (products.length === 0) {
        return (
            <CatalogEmptyState
                title="No products found"
                description="Add your first product to start managing your inventory."
                icon={<PackageOpen size={48} className="cat-text-primary" />}
            />
        );
    }

    if (viewMode === "table") {
        return <ProductTable products={products} onEdit={onEdit} onDelete={onDelete} />;
    }

    return <ProductGrid products={products} onView={onView} onEdit={onEdit} onDelete={onDelete} />;
};

export default ProductList;