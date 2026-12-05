// frontend/src/pages/catalog/ProductCreatePage.tsx

import { useNavigate } from "react-router-dom"; // Assuming react-router
import { useTenantSlug } from "@/hooks/tenants";
import { useCatalogContext } from "@/contexts/catalog";
import { ProductCreateForm } from "@/components/catalog/products";

export const ProductCreatePage = () => {
    const tenantSlug = useTenantSlug() || "";
    const navigate = useNavigate();
    const { categories, unitsOfMeasure } = useCatalogContext();

    return (
        <main className="cat-page-container cat-page-narrow">
            <header className="cat-page-header">
                <div>
                    <h1 className="cat-page-title">Create Product</h1>
                    <p className="cat-text-secondary">Add a new item to your catalog.</p>
                </div>
            </header>

            <div className="cat-card cat-p-6">
                <ProductCreateForm
                    tenantSlug={tenantSlug}
                    categories={categories}
                    unitsOfMeasure={unitsOfMeasure}
                    onSuccess={() => navigate(`/t/${tenantSlug}/catalog/products`)}
                    onCancel={() => navigate(`/t/${tenantSlug}/catalog/products`)}
                />
            </div>
        </main>
    );
};

export default ProductCreatePage;