// frontend/src/pages/catalog/ProductVariantsPage.tsx

import { useState } from "react";
import { useTenantSlug } from "@/hooks/tenants";
import { useProductVariants } from "@/hooks/catalog";
import {
    VariantTable,
    VariantEditForm,
    VariantDeleteDialog,
    VariantArchiveDialog
} from "@/components/catalog/variants";
import { Plus } from "lucide-react";
import type { ProductVariant } from "@/types/catalog";

export const ProductVariantsPage = () => {
    const tenantSlug = useTenantSlug() || "";
    const { items, loading, fetchList } = useProductVariants(tenantSlug);

    const [isCreateOpen, setIsCreateOpen] = useState(false);
    const [editingVariant, setEditingVariant] = useState<ProductVariant | null>(null);
    const [deletingVariant, setDeletingVariant] = useState<ProductVariant | null>(null);
    const [archivingVariant, setArchivingVariant] = useState<ProductVariant | null>(null);

    return (
        <main className="cat-page-container">
            <header className="cat-page-header">
                <div>
                    <h1 className="cat-page-title">Product Variants</h1>
                    <p className="cat-text-secondary">Manage variants across all your products.</p>
                </div>
                <button className="cat-btn cat-btn-primary" onClick={() => setIsCreateOpen(true)}>
                    <Plus size={16} /> Add Variant
                </button>
            </header>

            {loading ? <div>Loading...</div> : (
                <VariantTable
                    variants={items}
                    onEdit={setEditingVariant}
                    onDelete={setDeletingVariant}
                    onArchive={setArchivingVariant}
                />
            )}

            {/* Modals */}
            {isCreateOpen && (
                <div className="cat-modal-wrapper">
                    <div className="cat-modal">
                        <h2 className="cat-modal-title">Create Variant</h2>
                        {/* Note: Requires productId prop, usually passed via URL context or selector */}
                        <div className="cat-p-4">Please create variants from a specific product page.</div>
                    </div>
                </div>
            )}

            {editingVariant && (
                <div className="cat-modal-wrapper">
                    <div className="cat-modal">
                        <h2 className="cat-modal-title">Edit Variant</h2>
                        <VariantEditForm
                            tenantSlug={tenantSlug}
                            variant={editingVariant}
                            onSuccess={() => { setEditingVariant(null); fetchList(); }}
                            onCancel={() => setEditingVariant(null)}
                        />
                    </div>
                </div>
            )}

            <VariantDeleteDialog tenantSlug={tenantSlug} variant={deletingVariant} isOpen={!!deletingVariant} onClose={() => setDeletingVariant(null)} onSuccess={() => fetchList()} />
            <VariantArchiveDialog tenantSlug={tenantSlug} variant={archivingVariant} isOpen={!!archivingVariant} onClose={() => setArchivingVariant(null)} onSuccess={() => fetchList()} />
        </main>
    );
};

export default ProductVariantsPage;