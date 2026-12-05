// frontend/src/components/catalog/images/ProductImageCreateForm.tsx

import { useState } from "react";
import type { ProductImageCreatePayload, ProductImageRole } from "@/types/catalog";
import { useProductImages } from "@/hooks/catalog";
import { Loader2 } from "lucide-react";

export interface ProductImageCreateFormProps {
    tenantSlug: string;
    productId: string;
    onSuccess: () => void;
    onCancel: () => void;
}

export const ProductImageCreateForm = ({ tenantSlug, productId, onSuccess, onCancel }: ProductImageCreateFormProps) => {
    const { create, creating, error, clearError } = useProductImages(tenantSlug);

    const [formData, setFormData] = useState<ProductImageCreatePayload>({
        product: productId,
        url: "",
        alt_text: "",
        role: "gallery",
        is_primary: false,
    });

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        clearError();
        try {
            await create(formData);
            onSuccess();
        } catch (err) { }
    };

    return (
        <form className="cat-form" onSubmit={handleSubmit}>
            {error && <div className="cat-form-error-banner">{error.message}</div>}

            <div className="cat-form-group">
                <label className="cat-label">Image URL *</label>
                <input type="url" className="cat-input" value={formData.url} onChange={(e) => setFormData({ ...formData, url: e.target.value })} placeholder="https://..." required />
            </div>

            <div className="cat-form-group">
                <label className="cat-label">Alt Text</label>
                <input type="text" className="cat-input" value={formData.alt_text} onChange={(e) => setFormData({ ...formData, alt_text: e.target.value })} placeholder="Describe the image" />
            </div>

            <div className="cat-form-row">
                <div className="cat-form-group" style={{ flex: 1 }}>
                    <label className="cat-label">Role</label>
                    <select className="cat-input cat-select" value={formData.role} onChange={(e) => setFormData({ ...formData, role: e.target.value as ProductImageRole })}>
                        <option value="gallery">Gallery</option>
                        <option value="primary">Primary</option>
                        <option value="thumbnail">Thumbnail</option>
                        <option value="technical">Technical</option>
                    </select>
                </div>
                <div className="cat-form-group" style={{ flex: 1 }}>
                    <label className="cat-label">Display Order</label>
                    <input type="number" className="cat-input" value={formData.display_order || 0} onChange={(e) => setFormData({ ...formData, display_order: parseInt(e.target.value) || 0 })} />
                </div>
            </div>

            <div className="cat-checkbox-group">
                <label className="cat-checkbox-label">
                    <input type="checkbox" checked={formData.is_primary} onChange={(e) => setFormData({ ...formData, is_primary: e.target.checked })} />
                    <span>Set as Primary Image</span>
                </label>
            </div>

            <div className="cat-form-actions">
                <button type="button" className="cat-btn cat-btn-secondary" onClick={onCancel} disabled={creating}>Cancel</button>
                <button type="submit" className="cat-btn cat-btn-primary" disabled={creating}>
                    {creating ? <Loader2 size={16} className="cat-spin" /> : "Add Image"}
                </button>
            </div>
        </form>
    );
};

export default ProductImageCreateForm;