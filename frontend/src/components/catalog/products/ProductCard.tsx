// frontend/src/components/catalog/products/ProductCard.tsx

import type { Product } from "@/types/catalog";
import { CatalogStatusBadge, ProductTypeBadge, PriceDisplay, SkuDisplay } from "../common";
import { Package, Eye, Pencil, Trash2 } from "lucide-react";

export interface ProductCardProps {
    product: Product;
    onView: (product: Product) => void;
    onEdit: (product: Product) => void;
    onDelete: (product: Product) => void;
}

export const ProductCard = ({ product, onView, onEdit, onDelete }: ProductCardProps) => {
    return (
        <div className="cat-card cat-product-card">
            <div className="cat-card-header">
                <div className="cat-card-icon-wrapper">
                    <Package size={20} className="cat-text-primary" />
                </div>
                <div className="cat-card-title-group">
                    <h3 className="cat-card-title" title={product.name}>{product.name}</h3>
                    <SkuDisplay sku={product.sku} />
                </div>
            </div>

            <div className="cat-card-body">
                <div className="cat-card-tags">
                    <CatalogStatusBadge status={product.status} />
                    <ProductTypeBadge type={product.product_type} />
                </div>
                <div className="cat-card-price">
                    <PriceDisplay amount={product.sell_price} currency={product.currency} />
                </div>
            </div>

            <div className="cat-card-footer cat-card-actions">
                <button className="cat-icon-btn" onClick={() => onView(product)} title="View Details">
                    <Eye size={16} />
                </button>
                <button className="cat-icon-btn" onClick={() => onEdit(product)} title="Edit">
                    <Pencil size={16} />
                </button>
                <button className="cat-icon-btn cat-text-danger" onClick={() => onDelete(product)} title="Delete">
                    <Trash2 size={16} />
                </button>
            </div>
        </div>
    );
};

export default ProductCard;