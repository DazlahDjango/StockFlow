// frontend/src/pages/catalog/CategoriesPage.tsx

import { useState } from "react";
import { useTenantSlug } from "@/hooks/tenants";
import { useCategories } from "@/hooks/catalog";
import { useCatalogContext } from "@/contexts/catalog";
import {
    CategoryList,
    CategoryFilters,
    CategoryCreateForm,
    CategoryEditForm,
    CategoryDeleteDialog,
    CategoryArchiveDialog
} from "@/components/catalog/categories";
import { Plus } from "lucide-react";
import type { Category } from "@/types/catalog";

export const CategoriesPage = () => {
    const tenantSlug = useTenantSlug() || "";
    const { categories } = useCatalogContext(); // Bootstrapped list for parent select
    const { items, loading, error, fetchList } = useCategories(tenantSlug);

    const [filters, setFilters] = useState<any>({});
    const [isCreateOpen, setIsCreateOpen] = useState(false);
    const [editingCategory, setEditingCategory] = useState<Category | null>(null);
    const [deletingCategory, setDeletingCategory] = useState<Category | null>(null);
    const [archivingCategory, setArchivingCategory] = useState<Category | null>(null);

    const handleClearFilters = () => {
        setFilters({});
        fetchList({});
    };

    return (
        <main className="cat-page-container">
            <header className="cat-page-header">
                <div>
                    <h1 className="cat-page-title">Categories</h1>
                    <p className="cat-text-secondary">Manage your product hierarchy and organization.</p>
                </div>
                <button className="cat-btn cat-btn-primary" onClick={() => setIsCreateOpen(true)}>
                    <Plus size={16} /> Add Category
                </button>
            </header>

            <CategoryFilters filters={filters} onChange={setFilters} onClear={handleClearFilters} />

            {error && <div className="cat-form-error-banner">{error.message}</div>}

            {loading ? (
                <div className="cat-loading-state">Loading categories...</div>
            ) : (
                <CategoryList
                    categories={items}
                    onEdit={setEditingCategory}
                    onDelete={setDeletingCategory}
                    onView={() => { }} // Optional route transition
                />
            )}

            {/* Modals */}
            {isCreateOpen && (
                <div className="cat-modal-wrapper">
                    <div className="cat-modal">
                        <h2 className="cat-modal-title">Create Category</h2>
                        <CategoryCreateForm
                            tenantSlug={tenantSlug}
                            parentCategories={categories}
                            onSuccess={() => { setIsCreateOpen(false); fetchList(); }}
                            onCancel={() => setIsCreateOpen(false)}
                        />
                    </div>
                </div>
            )}

            {editingCategory && (
                <div className="cat-modal-wrapper">
                    <div className="cat-modal">
                        <h2 className="cat-modal-title">Edit Category</h2>
                        <CategoryEditForm
                            tenantSlug={tenantSlug}
                            category={editingCategory}
                            parentCategories={categories}
                            onSuccess={() => { setEditingCategory(null); fetchList(); }}
                            onCancel={() => setEditingCategory(null)}
                        />
                    </div>
                </div>
            )}

            <CategoryDeleteDialog
                tenantSlug={tenantSlug}
                category={deletingCategory}
                isOpen={!!deletingCategory}
                onClose={() => setDeletingCategory(null)}
                onSuccess={() => fetchList()}
            />

            <CategoryArchiveDialog
                tenantSlug={tenantSlug}
                category={archivingCategory}
                isOpen={!!archivingCategory}
                onClose={() => setArchivingCategory(null)}
                onSuccess={() => fetchList()}
            />
        </main>
    );
};

export default CategoriesPage;