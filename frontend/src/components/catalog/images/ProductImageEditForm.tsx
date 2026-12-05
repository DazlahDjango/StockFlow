// frontend/src/components/catalog/images/ProductImageEditForm.tsx

import { useState, useEffect } from "react";
import type { ProductImage, ProductImageUpdatePayload, ProductImageRole } from "@/types/catalog";
import { useProductImages } from "@/hooks/catalog";
import { Loader2 } from "lucide-react";

export interface ProductImageEditFormProps {
    tenantSlug: string;
    image: ProductImage;
    onSuccess: () => void;
    onCancel: () => void;
}

export const ProductImageEditForm = ({ tenantSlug, image, onSuccess, onCancel }: ProductImageEditFormProps) => {
    const { update, updating, error, clearError } = useProductImages(tenantSlug);

    const [formData, setFormData] = useState<ProductImageUpdatePayload>({
        url: image.url,
        alt_text: image.alt_text,
        role: image.role,
        display_order: image.display_order,
    });

    useEffect(() => { clearError(); }, [clearError]);

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        try {
            await update(image.id, formData);
            onSuccess();
        } catch (err) { }
    };

    return (
        <form className="cat-form" onSubmit={handleSubmit}>
            {error && <div className="cat-form-error-banner">{error.message}</div>}

            <div className="cat-form-group">
                <label className="cat-label">Image URL *</label>
                <input type="url" className="cat-input" value={formData.url} onChange={(e) => setFormData({ ...formData, url: e.target.value })} required />
            </div>

            <div className="cat-form-group">
                <label className="cat-label">Alt Text</label>
                <input type="text" className="cat-input" value={formData.alt_text} onChange={(e) => setFormData({ ...formData, alt_text: e.target.value })} />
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
                    <input type="number" className="cat-input" value={formData.display_order} onChange={(e) => setFormData({ ...formData, display_order: parseInt(e.target.value) || 0 })} />
                </div>
            </div>

            <div className="cat-form-actions">
                <button type="button" className="cat-btn cat-btn-secondary" onClick={onCancel} disabled={updating}>Cancel</button>
                <button type="submit" className="cat-btn cat-btn-primary" disabled={updating}>
                    {updating ? <Loader2 size={16} className="cat-spin" /> : "Save Changes"}
                </button>
            </div>
        </form>
    );
};

export default ProductImageEditForm;