// frontend/src/components/catalog/categories/CategoryEditForm.tsx

import { useState, useEffect } from "react";
import type { Category, CategoryUpdatePayload } from "@/types/catalog";
import { useCategories } from "@/hooks/catalog";
import { Loader2 } from "lucide-react";

export interface CategoryEditFormProps {
    tenantSlug: string;
    category: Category;
    parentCategories: Category[];
    onSuccess: () => void;
    onCancel: () => void;
}

export const CategoryEditForm = ({ tenantSlug, category, parentCategories, onSuccess, onCancel }: CategoryEditFormProps) => {
    const { update, updating, error, clearError } = useCategories(tenantSlug);

    const [formData, setFormData] = useState<CategoryUpdatePayload>({
        name: category.name,
        description: (category as any).description || "", // Cast if detail shape is needed
        parent: category.parent,
        status: category.status,
    });

    useEffect(() => {
        clearError();
    }, [clearError]);

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        try {
            await update(category.id, formData);
            onSuccess();
        } catch (err) {
            // Handled by middleware
        }
    };

    return (
        <form className="cat-form" onSubmit={handleSubmit}>
            {error && (
                <div className="cat-form-error-banner">
                    {error.message || "Failed to update category."}
                </div>
            )}

            <div className="cat-form-group">
                <label className="cat-label">Category Name *</label>
                <input
                    type="text"
                    className="cat-input"
                    value={formData.name}
                    onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                    required
                />
            </div>

            <div className="cat-form-group">
                <label className="cat-label">Parent Category</label>
                <select
                    className="cat-input cat-select"
                    value={formData.parent || ""}
                    onChange={(e) => setFormData({ ...formData, parent: e.target.value || null })}
                >
                    <option value="">None (Top Level)</option>
                    {parentCategories.filter(c => c.id !== category.id).map((c) => (
                        <option key={c.id} value={c.id}>{c.name}</option>
                    ))}
                </select>
            </div>

            <div className="cat-form-group">
                <label className="cat-label">Status</label>
                <select
                    className="cat-input cat-select"
                    value={formData.status || ""}
                    onChange={(e) => setFormData({ ...formData, status: e.target.value as any })}
                >
                    <option value="active">Active</option>
                    <option value="draft">Draft</option>
                    <option value="inactive">Inactive</option>
                </select>
            </div>

            <div className="cat-form-actions">
                <button type="button" className="cat-btn cat-btn-secondary" onClick={onCancel} disabled={updating}>
                    Cancel
                </button>
                <button type="submit" className="cat-btn cat-btn-primary" disabled={updating}>
                    {updating ? <Loader2 size={16} className="cat-spin" /> : "Save Changes"}
                </button>
            </div>
        </form>
    );
};

export default CategoryEditForm;