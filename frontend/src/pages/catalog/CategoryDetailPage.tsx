// frontend/src/pages/catalog/CategoryDetailPage.tsx

import { useState } from "react";
import { useParams, useNavigate } from "react-router-dom";
import { useTenantSlug } from "@/hooks/tenants";
import { useCategories } from "@/hooks/catalog";
import { CategoryBreadcrumb, CategoryEditForm } from "@/components/catalog/categories";
import { useProducts } from "@/hooks/catalog";
import { ProductList } from "@/components/catalog/products";

export const CategoryDetailPage = () => {
    const tenantSlug = useTenantSlug() || "";
    const { categoryId } = useParams<{ categoryId: string }>();
    const navigate = useNavigate();

    // In a real app, you'd fetch the specific category detail here. 
    // For now, assuming the category is in the loaded list.
    const { items: categories, fetchList: fetchCategories } = useCategories(tenantSlug);
    const category = categories.find(c => c.id === categoryId);

    const { items: products, loading: _productsLoading } = useProducts(tenantSlug, { category: categoryId });

    const [isEditing, setIsEditing] = useState(false);

    if (!category) return <main className="cat-page-container">Category not found.</main>;

    return (
        <main className="cat-page-container">
            <header className="cat-page-header">
                <div>
                    <CategoryBreadcrumb
                        path={[category]} // Simplified path for now
                        onNavigate={(id) => navigate(`/t/${tenantSlug}/catalog/categories/${id}`)}
                    />
                    <h1 className="cat-page-title">{category.name}</h1>
                    <p className="cat-text-secondary">{(category as any).description || "No description."}</p>
                </div>
            </header>

            {isEditing ? (
                <div className="cat-card cat-p-6">
                    <CategoryEditForm
                        tenantSlug={tenantSlug}
                        category={category}
                        parentCategories={categories}
                        onSuccess={() => { setIsEditing(false); fetchCategories(); }}
                        onCancel={() => setIsEditing(false)}
                    />
                </div>
            ) : (
                <div className="cat-detail-section">
                    <h3 className="cat-section-title">Products in this category</h3>
                    <ProductList
                        products={products}
                        viewMode="table"
                        onView={(p) => navigate(`/t/${tenantSlug}/catalog/products/${p.id}`)}
                        onEdit={(p) => navigate(`/t/${tenantSlug}/catalog/products/${p.id}/edit`)}
                        onDelete={() => { }} // Handle delete
                    />
                </div>
            )}
        </main>
    );
};

export default CategoryDetailPage;