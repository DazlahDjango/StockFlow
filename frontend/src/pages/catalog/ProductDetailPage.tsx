// frontend/src/pages/catalog/ProductDetailPage.tsx

import { useParams, useNavigate } from "react-router-dom";
import { useTenantSlug } from "@/hooks/tenants";
import { useProductDetail } from "@/hooks/catalog";
import { ProductDetail } from "@/components/catalog/products";
import { Pencil } from "lucide-react";
import type { ProductDetail as ProductDetailType } from "@/types/catalog"; // <-- ADD THIS IMPORT

export const ProductDetailPage = () => {
    const tenantSlug = useTenantSlug() || "";
    const { productId } = useParams<{ productId: string }>();
    const navigate = useNavigate();
    const { product, loading, error } = useProductDetail(tenantSlug, productId);

    if (loading) return <main className="cat-page-container">Loading product...</main>;
    if (error || !product) return <main className="cat-page-container">Product not found.</main>;

    return (
        <main className="cat-page-container">
            <header className="cat-page-header">
                <div>
                    <h1 className="cat-page-title">Product Details</h1>
                </div>
                <button
                    className="cat-btn cat-btn-secondary"
                    onClick={() => navigate(`/t/${tenantSlug}/catalog/products/${product.id}/edit`)}
                >
                    <Pencil size={16} /> Edit Product
                </button>
            </header>

            {/* THE FIX IS HERE: Casting the product to ProductDetailType */}
            <ProductDetail product={product as ProductDetailType} />
        </main>
    );
};

export default ProductDetailPage;