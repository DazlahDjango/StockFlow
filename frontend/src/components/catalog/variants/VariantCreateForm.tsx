// frontend/src/components/catalog/variants/VariantCreateForm.tsx

import { useState } from "react";
import type { ProductVariantCreatePayload } from "@/types/catalog";
import { useProductVariants } from "@/hooks/catalog";
import { Loader2 } from "lucide-react";
import { DecimalInput } from "../common";

export interface VariantCreateFormProps {
    tenantSlug: string;
    productId: string; // The parent product
    productSku: string;
    onSuccess: () => void;
    onCancel: () => void;
}

export const VariantCreateForm = ({ tenantSlug, productId, productSku, onSuccess, onCancel }: VariantCreateFormProps) => {
    const { create, creating, error, clearError } = useProductVariants(tenantSlug);

    const [formData, setFormData] = useState<ProductVariantCreatePayload>({
        product: productId,
        name: "",
        sku: "",
        barcode: "",
        is_default: false,
        is_stock_tracked: true,
        cost_price: "0.00",
        sell_price: "0.00",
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
                <label className="cat-label">Parent Product</label>
                <input type="text" className="cat-input" value={productSku} disabled />
            </div>

            <div className="cat-form-row">
                <div className="cat-form-group" style={{ flex: 1 }}>
                    <label className="cat-label">Variant Name *</label>
                    <input type="text" className="cat-input" value={formData.name} onChange={(e) => setFormData({ ...formData, name: e.target.value })} placeholder="e.g. Large / Blue" required />
                </div>
                <div className="cat-form-group" style={{ width: "180px" }}>
                    <label className="cat-label">SKU *</label>
                    <input type="text" className="cat-input" value={formData.sku} onChange={(e) => setFormData({ ...formData, sku: e.target.value })} placeholder="VAR-001" required />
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

            <div className="cat-checkbox-group">
                <label className="cat-checkbox-label">
                    <input type="checkbox" checked={formData.is_default} onChange={(e) => setFormData({ ...formData, is_default: e.target.checked })} />
                    <span>Set as default variant</span>
                </label>
                <label className="cat-checkbox-label">
                    <input type="checkbox" checked={formData.is_stock_tracked} onChange={(e) => setFormData({ ...formData, is_stock_tracked: e.target.checked })} />
                    <span>Track stock for this variant</span>
                </label>
            </div>

            <div className="cat-form-actions">
                <button type="button" className="cat-btn cat-btn-secondary" onClick={onCancel} disabled={creating}>Cancel</button>
                <button type="submit" className="cat-btn cat-btn-primary" disabled={creating}>
                    {creating ? <Loader2 size={16} className="cat-spin" /> : "Create Variant"}
                </button>
            </div>
        </form>
    );
};

export default VariantCreateForm;