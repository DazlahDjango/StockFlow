// frontend/src/components/catalog/products/ProductDetail.tsx

import type { ProductDetail as ProductDetailType } from "@/types/catalog";
import { ProductHeader } from "./ProductHeader";
import { Tag, Box, Image as ImageIcon } from "lucide-react";

export interface ProductDetailProps {
    product: ProductDetailType;
}

export const ProductDetail = ({ product }: ProductDetailProps) => {
    return (
        <div className="cat-product-detail">
            <ProductHeader product={product} />

            <div className="cat-detail-grid">
                <div className="cat-detail-main">
                    <section className="cat-detail-section">
                        <h3 className="cat-section-title"><Tag size={16} /> Description</h3>
                        <p className="cat-text-secondary">{product.description || "No description provided."}</p>
                    </section>

                    {/* Placeholder for Variants Table */}
                    <section className="cat-detail-section">
                        <h3 className="cat-section-title"><Box size={16} /> Variants ({product.variant_count || 0})</h3>
                        <div className="cat-placeholder-box">Variant management coming soon...</div>
                    </section>

                    {/* Placeholder for Images */}
                    <section className="cat-detail-section">
                        <h3 className="cat-section-title"><ImageIcon size={16} /> Images ({product.image_count || 0})</h3>
                        <div className="cat-placeholder-box">Image gallery coming soon...</div>
                    </section>
                </div>

                <div className="cat-detail-sidebar">
                    <div className="cat-card">
                        <h3 className="cat-card-title">Details</h3>
                        <ul className="cat-detail-list">
                            <li><span>Category</span> <strong>{product.category_name || "None"}</strong></li>
                            <li><span>UoM</span> <strong>{product.unit_of_measure_code || "None"}</strong></li>
                            <li><span>Cost Price</span> <strong>{product.cost_price}</strong></li>
                            <li><span>Barcode</span> <strong>{product.barcode || "—"}</strong></li>
                        </ul>
                    </div>
                </div>
            </div>
        </div>
    );
};

export default ProductDetail;