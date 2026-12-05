import { useParams, useNavigate } from "react-router-dom";
import { useTenantSlug } from "@/hooks/tenants";
import { useProductDetail } from "@/hooks/catalog";
import { useCatalogContext } from "@/contexts/catalog";
import { ProductEditForm } from "@/components/catalog/products";

export const ProductEditPage = () => {
    const tenantSlug = useTenantSlug() || "";
    const { productId } = useParams<{ productId: string }>();
    const navigate = useNavigate();
    const { categories, unitsOfMeasure } = useCatalogContext();
    const { product, loading, error } = useProductDetail(tenantSlug, productId);

    if (loading) return <main className="cat-page-container">Loading product...</main>;
    if (error || !product) return <main className="cat-page-container">Product not found.</main>;

    return (
        <main className="cat-page-container cat-page-narrow">
            <header className="cat-page-header">
                <div>
                    <h1 className="cat-page-title">Edit Product</h1>
                    <p className="cat-text-secondary">Update details for {product.name}</p>
                </div>
            </header>

            <div className="cat-card cat-p-6">
                <ProductEditForm
                    tenantSlug={tenantSlug}
                    product={product as any} // Cast to satisfy the form type
                    categories={categories}
                    unitsOfMeasure={unitsOfMeasure}
                    onSuccess={() => navigate(`/t/${tenantSlug}/catalog/products/${product.id}`)}
                    onCancel={() => navigate(`/t/${tenantSlug}/catalog/products/${product.id}`)}
                />
            </div>
        </main>
    );
};

export default ProductEditPage;