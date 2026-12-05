// frontend/src/pages/catalog/ProductsPage.tsx

import { useState } from "react";
import { useTenantSlug } from "@/hooks/tenants";
import { useProducts } from "@/hooks/catalog";
import { useCatalogContext } from "@/contexts/catalog";
import {
    ProductList,
    ProductFilters,
    ProductDeleteDialog,
    ProductPublishDialog,
    ProductDiscontinueDialog,
    ProductArchiveDialog
} from "@/components/catalog/products";
import { Plus } from "lucide-react";
import type { Product } from "@/types/catalog";

export const ProductsPage = () => {
    const tenantSlug = useTenantSlug() || "";
    const { productViewMode, setProductViewMode } = useCatalogContext();
    const { items, loading, fetchList } = useProducts(tenantSlug);

    const [filters, setFilters] = useState<any>({});
    const [deletingProduct, setDeletingProduct] = useState<Product | null>(null);
    const [publishingProduct, setPublishingProduct] = useState<Product | null>(null);
    const [discontinuingProduct, setDiscontinuingProduct] = useState<Product | null>(null);
    const [archivingProduct, setArchivingProduct] = useState<Product | null>(null);

    return (
        <main className="cat-page-container">
            <header className="cat-page-header">
                <div>
                    <h1 className="cat-page-title">Products</h1>
                    <p className="cat-text-secondary">Manage your product catalog, pricing, and variants.</p>
                </div>
                <a href={`/t/${tenantSlug}/catalog/products/new`} className="cat-btn cat-btn-primary">
                    <Plus size={16} /> Add Product
                </a>
            </header>

            <ProductFilters
                filters={filters}
                onChange={setFilters}
                onClear={() => { setFilters({}); fetchList({}); }}
                viewMode={productViewMode as any}
                onViewChange={(mode) => setProductViewMode(mode as any)}
            />

            {loading ? <div>Loading...</div> : (
                <ProductList
                    products={items}
                    viewMode={productViewMode as any}
                    onView={(p) => window.location.href = `/t/${tenantSlug}/catalog/products/${p.id}`}
                    onEdit={(p) => window.location.href = `/t/${tenantSlug}/catalog/products/${p.id}/edit`}
                    onDelete={setDeletingProduct}
                />
            )}

            {/* Action Dialogs */}
            <ProductDeleteDialog tenantSlug={tenantSlug} product={deletingProduct} isOpen={!!deletingProduct} onClose={() => setDeletingProduct(null)} onSuccess={() => fetchList()} />
            <ProductPublishDialog tenantSlug={tenantSlug} product={publishingProduct} isOpen={!!publishingProduct} onClose={() => setPublishingProduct(null)} onSuccess={() => fetchList()} />
            <ProductDiscontinueDialog tenantSlug={tenantSlug} product={discontinuingProduct} isOpen={!!discontinuingProduct} onClose={() => setDiscontinuingProduct(null)} onSuccess={() => fetchList()} />
            <ProductArchiveDialog tenantSlug={tenantSlug} product={archivingProduct} isOpen={!!archivingProduct} onClose={() => setArchivingProduct(null)} onSuccess={() => fetchList()} />
        </main>
    );
};

export default ProductsPage;