// frontend/src/components/catalog/attributes/ProductAttributeEditForm.tsx

import { useState, useEffect } from "react";
import type { ProductAttribute, ProductAttributeUpdatePayload } from "@/types/catalog";
import { useProductAttributes } from "@/hooks/catalog";
import { Loader2 } from "lucide-react";

export interface ProductAttributeEditFormProps {
    tenantSlug: string;
    attribute: ProductAttribute;
    onSuccess: () => void;
    onCancel: () => void;
}

export const ProductAttributeEditForm = ({ tenantSlug, attribute, onSuccess, onCancel }: ProductAttributeEditFormProps) => {
    const { update, updating, error, clearError } = useProductAttributes(tenantSlug);

    const [formData, setFormData] = useState<ProductAttributeUpdatePayload>({
        name: attribute.name,
        code: attribute.code,
        value_type: attribute.value_type,
        scope: attribute.scope,
        status: attribute.status,
        is_required: attribute.is_required,
        is_filterable: attribute.is_filterable,
        is_variant_defining: attribute.is_variant_defining,
    });

    useEffect(() => { clearError(); }, [clearError]);

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        try {
            await update(attribute.id, formData);
            onSuccess();
        } catch (err) { }
    };

    return (
        <form className="cat-form" onSubmit={handleSubmit}>
            {error && <div className="cat-form-error-banner">{error.message}</div>}

            <div className="cat-form-row">
                <div className="cat-form-group" style={{ flex: 1 }}>
                    <label className="cat-label">Name *</label>
                    <input type="text" className="cat-input" value={formData.name} onChange={(e) => setFormData({ ...formData, name: e.target.value })} required />
                </div>
                <div className="cat-form-group" style={{ width: "150px" }}>
                    <label className="cat-label">Code *</label>
                    <input type="text" className="cat-input" value={formData.code} onChange={(e) => setFormData({ ...formData, code: e.target.value })} required />
                </div>
            </div>

            <div className="cat-form-row">
                <div className="cat-form-group" style={{ flex: 1 }}>
                    <label className="cat-label">Value Type *</label>
                    <select className="cat-input cat-select" value={formData.value_type} onChange={(e) => setFormData({ ...formData, value_type: e.target.value as any })} required>
                        <option value="text">Text</option>
                        <option value="number">Number</option>
                        <option value="decimal">Decimal</option>
                        <option value="boolean">Boolean</option>
                        <option value="date">Date</option>
                        <option value="datetime">Date & Time</option>
                        <option value="select">Select</option>
                        <option value="color">Color</option>
                    </select>
                </div>
                <div className="cat-form-group" style={{ flex: 1 }}>
                    <label className="cat-label">Status</label>
                    <select className="cat-input cat-select" value={formData.status} onChange={(e) => setFormData({ ...formData, status: e.target.value as any })}>
                        <option value="active">Active</option>
                        <option value="draft">Draft</option>
                        <option value="inactive">Inactive</option>
                    </select>
                </div>
            </div>

            <div className="cat-checkbox-group">
                <label className="cat-checkbox-label">
                    <input type="checkbox" checked={formData.is_required} onChange={(e) => setFormData({ ...formData, is_required: e.target.checked })} />
                    <span>Required field</span>
                </label>
                <label className="cat-checkbox-label">
                    <input type="checkbox" checked={formData.is_filterable} onChange={(e) => setFormData({ ...formData, is_filterable: e.target.checked })} />
                    <span>Filterable</span>
                </label>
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

export default ProductAttributeEditForm;