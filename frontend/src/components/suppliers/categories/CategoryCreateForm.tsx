// frontend/src/components/suppliers/categories/CategoryCreateForm.tsx

import { useState } from "react";
import type { SupplierCategoryCreatePayload, SupplierCategoryTreeNode } from "@/types/suppliers";
import CategoryParentPicker from "./CategoryParentPicker";
import { LuSave, LuX } from "react-icons/lu";

interface CategoryCreateFormProps {
    tree: SupplierCategoryTreeNode[];
    onSubmit: (payload: SupplierCategoryCreatePayload) => void;
    onCancel: () => void;
    isSubmitting?: boolean;
}

const CategoryCreateForm = ({ tree, onSubmit, onCancel, isSubmitting }: CategoryCreateFormProps) => {
    const [formData, setFormData] = useState<SupplierCategoryCreatePayload>({
        name: "",
        slug: "",
        description: "",
        parent_id: null,
        is_active: true,
    });

    const handleChange = (e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement>) => {
        const { name, value, type } = e.target;
        const checked = (e.target as HTMLInputElement).checked;
        setFormData((prev) => ({
            ...prev,
            [name]: type === "checkbox" ? checked : value,
        }));
    };

    const handleSubmit = (e: React.FormEvent) => {
        e.preventDefault();
        onSubmit(formData);
    };

    return (
        <form className="sup-form" onSubmit={handleSubmit}>
            <div className="sup-form__group">
                <label>Category Name *</label>
                <input name="name" type="text" required value={formData.name} onChange={handleChange} className="sup-input" />
            </div>

            <div className="sup-form__group">
                <label>Slug (Optional)</label>
                <input name="slug" type="text" value={formData.slug || ""} onChange={handleChange} className="sup-input" placeholder="Auto-generated if left blank" />
            </div>

            <div className="sup-form__group">
                <label>Parent Category</label>
                <CategoryParentPicker
                    tree={tree}
                    selectedId={formData.parent_id || null}
                    onChange={(id) => setFormData(prev => ({ ...prev, parent_id: id }))}
                />
            </div>

            <div className="sup-form__group">
                <label>Description</label>
                <textarea name="description" value={formData.description || ""} onChange={handleChange} className="sup-input sup-input--textarea" rows={3} />
            </div>

            <div className="sup-checkbox sup-mt-2">
                <input type="checkbox" name="is_active" checked={formData.is_active} onChange={handleChange} />
                <label>Category is Active</label>
            </div>

            <div className="sup-form__actions">
                <button type="button" className="sup-btn sup-btn--secondary" onClick={onCancel} disabled={isSubmitting}>
                    <LuX size={16} /> Cancel
                </button>
                <button type="submit" className="sup-btn sup-btn--primary" disabled={isSubmitting}>
                    <LuSave size={16} /> {isSubmitting ? "Saving..." : "Create Category"}
                </button>
            </div>
        </form>
    );
};

export default CategoryCreateForm;