// frontend/src/components/catalog/categories/CategoryCreateForm.tsx

import { useState } from "react";
import type { CategoryCreatePayload, Category } from "@/types/catalog";
import { useAppDispatch } from "@/store/hooks";
import { useCategories } from "@/hooks/catalog"; // assuming we can access the parent options from context or props
import { Loader2 } from "lucide-react";

export interface CategoryCreateFormProps {
    tenantSlug: string;
    parentCategories: Category[]; // Passed from provider context usually
    onSuccess: () => void;
    onCancel: () => void;
}

export const CategoryCreateForm = ({ tenantSlug, parentCategories, onSuccess, onCancel }: CategoryCreateFormProps) => {
    const dispatch = useAppDispatch();
    const { create, creating, error, clearError } = useCategories(tenantSlug);

    const [formData, setFormData] = useState<CategoryCreatePayload>({
        name: "",
        description: "",
        parent: null,
    });

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        clearError();
        try {
            await create(formData);
            onSuccess();
        } catch (err) {
            // Error handled by Redux slice and error middleware
        }
    };

    return (
        <form className="cat-form" onSubmit={handleSubmit}>
            {error && (
                <div className="cat-form-error-banner">
                    {error.message || "Failed to create category."}
                </div>
            )}

            <div className="cat-form-group">
                <label className="cat-label">Category Name *</label>
                <input
                    type="text"
                    className="cat-input"
                    value={formData.name}
                    onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                    placeholder="e.g. Electronics"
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
                    {parentCategories.map((c) => (
                        <option key={c.id} value={c.id}>{c.name}</option>
                    ))}
                </select>
            </div>

            <div className="cat-form-group">
                <label className="cat-label">Description</label>
                <textarea
                    className="cat-input cat-textarea"
                    value={formData.description}
                    onChange={(e) => setFormData({ ...formData, description: e.target.value })}
                    placeholder="Optional description..."
                    rows={3}
                />
            </div>

            <div className="cat-form-actions">
                <button type="button" className="cat-btn cat-btn-secondary" onClick={onCancel} disabled={creating}>
                    Cancel
                </button>
                <button type="submit" className="cat-btn cat-btn-primary" disabled={creating}>
                    {creating ? <Loader2 size={16} className="cat-spin" /> : "Create Category"}
                </button>
            </div>
        </form>
    );
};

export default CategoryCreateForm;