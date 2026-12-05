// frontend/src/components/catalog/variants/VariantEditForm.tsx

import { useState, useEffect } from "react";
import type { ProductVariant, ProductVariantUpdatePayload } from "@/types/catalog";
import { useProductVariants } from "@/hooks/catalog";
import { Loader2 } from "lucide-react";
import { DecimalInput } from "../common";

export interface VariantEditFormProps {
    tenantSlug: string;
    variant: ProductVariant;
    onSuccess: () => void;
    onCancel: () => void;
}

export const VariantEditForm = ({ tenantSlug, variant, onSuccess, onCancel }: VariantEditFormProps) => {
    const { update, updating, error, clearError } = useProductVariants(tenantSlug);

    const [formData, setFormData] = useState<ProductVariantUpdatePayload>({
        name: variant.name,
        sku: variant.sku,
        barcode: variant.barcode,
        status: variant.status,
        is_default: variant.is_default,
        is_stock_tracked: variant.is_stock_tracked,
        cost_price: variant.cost_price,
        sell_price: variant.sell_price,
    });

    useEffect(() => { clearError(); }, [clearError]);

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        try {
            await update(variant.id, formData);
            onSuccess();
        } catch (err) { }
    };

    return (
        <form className="cat-form" onSubmit={handleSubmit}>
            {error && <div className="cat-form-error-banner">{error.message}</div>}

            <div className="cat-form-row">
                <div className="cat-form-group" style={{ flex: 1 }}>
                    <label className="cat-label">Variant Name *</label>
                    <input type="text" className="cat-input" value={formData.name} onChange={(e) => setFormData({ ...formData, name: e.target.value })} required />
                </div>
                <div className="cat-form-group" style={{ width: "180px" }}>
                    <label className="cat-label">SKU *</label>
                    <input type="text" className="cat-input" value={formData.sku} onChange={(e) => setFormData({ ...formData, sku: e.target.value })} required />
                </div>
            </div>

            <div className="cat-form-row">
                <div className="cat-form-group" style={{ flex: 1 }}>
                    <label className="cat-label">Sell Price</label>
                    <DecimalInput value={formData.sell_price || "0.00"} onChange={(val) => setFormData({ ...formData, sell_price: val })} />
                </div>
                <div className="cat-form-group" style={{ flex: 1 }}>
                    <label className="cat-label">Cost Price</label>
                    <DecimalInput value={formData.cost_price || "0.00"} onChange={(val) => setFormData({ ...formData, cost_price: val })} />
                </div>
            </div>

            <div className="cat-form-group">
                <label className="cat-label">Status</label>
                <select className="cat-input cat-select" value={formData.status} onChange={(e) => setFormData({ ...formData, status: e.target.value as any })}>
                    <option value="active">Active</option>
                    <option value="draft">Draft</option>
                    <option value="inactive">Inactive</option>
                    <option value="discontinued">Discontinued</option>
                </select>
            </div>

            <div className="cat-checkbox-group">
                <label className="cat-checkbox-label">
                    <input type="checkbox" checked={formData.is_default} onChange={(e) => setFormData({ ...formData, is_default: e.target.checked })} />
                    <span>Set as default variant</span>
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

export default VariantEditForm;