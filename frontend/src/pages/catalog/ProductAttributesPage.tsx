// frontend/src/pages/catalog/ProductAttributesPage.tsx

import { useState } from "react";
import { useTenantSlug } from "@/hooks/tenants";
import { useProductAttributes } from "@/hooks/catalog";
import {
    ProductAttributeList,
    ProductAttributeFilters,
    ProductAttributeCreateForm,
    ProductAttributeEditForm,
    ProductAttributeDeleteDialog
} from "@/components/catalog/attributes";
import { Plus } from "lucide-react";
import type { ProductAttribute } from "@/types/catalog";

export const ProductAttributesPage = () => {
    const tenantSlug = useTenantSlug() || "";
    const { items, loading, fetchList } = useProductAttributes(tenantSlug);

    const [filters, setFilters] = useState<any>({});
    const [isCreateOpen, setIsCreateOpen] = useState(false);
    const [editingAttr, setEditingAttr] = useState<ProductAttribute | null>(null);
    const [deletingAttr, setDeletingAttr] = useState<ProductAttribute | null>(null);

    return (
        <main className="cat-page-container">
            <header className="cat-page-header">
                <div>
                    <h1 className="cat-page-title">Product Attributes</h1>
                    <p className="cat-text-secondary">Define custom fields like Color, Size, or Material.</p>
                </div>
                <button className="cat-btn cat-btn-primary" onClick={() => setIsCreateOpen(true)}>
                    <Plus size={16} /> Add Attribute
                </button>
            </header>

            <ProductAttributeFilters filters={filters} onChange={setFilters} onClear={() => { setFilters({}); fetchList({}); }} />

            {loading ? <div>Loading...</div> : <ProductAttributeList attributes={items} onEdit={setEditingAttr} onDelete={setDeletingAttr} />}

            {/* Modals */}
            {isCreateOpen && (
                <div className="cat-modal-wrapper">
                    <div className="cat-modal">
                        <h2 className="cat-modal-title">Create Attribute</h2>
                        <ProductAttributeCreateForm tenantSlug={tenantSlug} onSuccess={() => { setIsCreateOpen(false); fetchList(); }} onCancel={() => setIsCreateOpen(false)} />
                    </div>
                </div>
            )}

            {editingAttr && (
                <div className="cat-modal-wrapper">
                    <div className="cat-modal">
                        <h2 className="cat-modal-title">Edit Attribute</h2>
                        <ProductAttributeEditForm tenantSlug={tenantSlug} attribute={editingAttr} onSuccess={() => { setEditingAttr(null); fetchList(); }} onCancel={() => setEditingAttr(null)} />
                    </div>
                </div>
            )}

            <ProductAttributeDeleteDialog tenantSlug={tenantSlug} attribute={deletingAttr} isOpen={!!deletingAttr} onClose={() => setDeletingAttr(null)} onSuccess={() => fetchList()} />
        </main>
    );
};

export default ProductAttributesPage;