// frontend/src/components/catalog/products/ProductHeader.tsx

import type { ProductDetail } from "@/types/catalog";
import { CatalogStatusBadge, LifecycleBadge, PriceDisplay, SkuDisplay } from "../common";

export interface ProductHeaderProps {
    product: ProductDetail;
}

export const ProductHeader = ({ product }: ProductHeaderProps) => {
    return (
        <div className="cat-product-header">
            <div className="cat-product-header-main">
                <h1 className="cat-page-title">{product.name}</h1>
                <div className="cat-product-meta">
                    <SkuDisplay sku={product.sku} />
                    <CatalogStatusBadge status={product.status} />
                    <LifecycleBadge stage={product.lifecycle_stage} />
                </div>
            </div>
            <div className="cat-product-header-side">
                <div className="cat-price-block">
                    <span className="cat-label">Sell Price</span>
                    <PriceDisplay amount={product.sell_price} currency={product.currency} className="cat-price-large" />
                </div>
            </div>
        </div>
    );
};

export default ProductHeader;