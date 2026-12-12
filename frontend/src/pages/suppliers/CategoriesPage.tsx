// frontend/src/pages/suppliers/CategoriesPage.tsx

import { useState } from "react";
import { useTenantSlug } from "@/hooks/tenants";
import { useSupplierCategories } from "@/hooks/suppliers";
import { CategoryTree, CategoryTreeTable, CategoryCreateForm, CategoryDeleteDialog, CategoryMoveDialog } from "@/components/suppliers/categories";
import { LuLayoutGrid, LuList, LuPlus } from "react-icons/lu";
import type { SupplierCategory } from "@/types/suppliers";

const CategoriesPage = () => {
    const tenantSlug = useTenantSlug() || "";
    const { tree, create, remove, move } = useSupplierCategories(tenantSlug);

    const [viewMode, setViewMode] = useState<"tree" | "table">("tree");
    const [isCreateOpen, setIsCreateOpen] = useState(false);
    const [deletingItem, setDeletingItem] = useState<SupplierCategory | null>(null);
    const [movingItem, setMovingItem] = useState<SupplierCategory | null>(null);

    return (
        <div className="sup-page">
            <div className="sup-page__header">
                <div>
                    <h1 className="sup-page__title">Supplier Categories</h1>
                    <p className="sup-page__desc">Organize your suppliers into groups for easier filtering.</p>
                </div>
                <button type="button" className="sup-btn sup-btn--primary" onClick={() => setIsCreateOpen(true)}>
                    <LuPlus size={16} /> New Category
                </button>
            </div>

            <div className="sup-page__toolbar sup-justify-between">
                <div className="sup-flex-align-center sup-gap-2">
                    <button
                        type="button"
                        className={`sup-icon-btn ${viewMode === "tree" ? "sup-icon-btn--active" : ""}`}
                        onClick={() => setViewMode("tree")}
                    >
                        <LuList size={16} />
                    </button>
                    <button
                        type="button"
                        className={`sup-icon-btn ${viewMode === "table" ? "sup-icon-btn--active" : ""}`}
                        onClick={() => setViewMode("table")}
                    >
                        <LuLayoutGrid size={16} />
                    </button>
                </div>
            </div>

            {viewMode === "tree" ? (
                <CategoryTree
                    nodes={tree}
                    onDelete={setDeletingItem}
                    onMove={setMovingItem}
                />
            ) : (
                <CategoryTreeTable
                    tree={tree}
                    onDelete={setDeletingItem}
                    onMove={setMovingItem}
                />
            )}

            {isCreateOpen && (
                <div className="sup-dialog-overlay">
                    <div className="sup-dialog">
                        <h3 className="sup-dialog__title">New Category</h3>
                        <CategoryCreateForm
                            tree={tree}
                            onSubmit={async (d) => { await create(d); setIsCreateOpen(false); }}
                            onCancel={() => setIsCreateOpen(false)}
                        />
                    </div>
                </div>
            )}

            <CategoryDeleteDialog
                category={deletingItem}
                isOpen={!!deletingItem}
                onClose={() => setDeletingItem(null)}
                onConfirm={async () => {
                    await remove(deletingItem!.id);
                    setDeletingItem(null);
                }}
            />

            <CategoryMoveDialog
                category={movingItem}
                tree={tree}
                isOpen={!!movingItem}
                onClose={() => setMovingItem(null)}
                onMove={async (payload) => {
                    await move(movingItem!.id, payload);
                    setMovingItem(null);
                }}
            />
        </div>
    );
};

export default CategoriesPage;