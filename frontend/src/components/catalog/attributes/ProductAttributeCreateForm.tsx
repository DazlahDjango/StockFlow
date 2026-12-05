// frontend/src/components/catalog/attributes/ProductAttributeCreateForm.tsx

import { useState } from "react";
import type { ProductAttributeCreatePayload } from "@/types/catalog";
import { useProductAttributes } from "@/hooks/catalog";
import { Loader2 } from "lucide-react";

export interface ProductAttributeCreateFormProps {
    tenantSlug: string;
    onSuccess: () => void;
    onCancel: () => void;
}

export const ProductAttributeCreateForm = ({ tenantSlug, onSuccess, onCancel }: ProductAttributeCreateFormProps) => {
    const { create, creating, error, clearError } = useProductAttributes(tenantSlug);

    const [formData, setFormData] = useState<ProductAttributeCreatePayload>({
        name: "",
        code: "",
        value_type: "text",
        scope: "product",
        status: "active",
        is_required: false,
        is_filterable: false,
        is_variant_defining: false,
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
                    <label className="cat-label">Scope *</label>
                    <select className="cat-input cat-select" value={formData.scope} onChange={(e) => setFormData({ ...formData, scope: e.target.value as any })} required>
                        <option value="product">Product Only</option>
                        <option value="variant">Variant Only</option>
                        <option value="both">Both</option>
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
                <label className="cat-checkbox-label">
                    <input type="checkbox" checked={formData.is_variant_defining} onChange={(e) => setFormData({ ...formData, is_variant_defining: e.target.checked })} />
                    <span>Defines Variants</span>
                </label>
            </div>

            <div className="cat-form-actions">
                <button type="button" className="cat-btn cat-btn-secondary" onClick={onCancel} disabled={creating}>Cancel</button>
                <button type="submit" className="cat-btn cat-btn-primary" disabled={creating}>
                    {creating ? <Loader2 size={16} className="cat-spin" /> : "Create Attribute"}
                </button>
            </div>
        </form>
    );
};

export default ProductAttributeCreateForm;