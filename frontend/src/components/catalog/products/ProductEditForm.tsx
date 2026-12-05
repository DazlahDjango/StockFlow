// frontend/src/components/catalog/products/ProductEditForm.tsx

import { useState, useEffect } from "react";
import type { ProductDetail, ProductUpdatePayload, Category, UnitOfMeasure } from "@/types/catalog";
import { useProducts } from "@/hooks/catalog";
import { Loader2 } from "lucide-react";
import { DecimalInput } from "../common";

export interface ProductEditFormProps {
    tenantSlug: string;
    product: ProductDetail;
    categories: Category[];
    unitsOfMeasure: UnitOfMeasure[];
    onSuccess: () => void;
    onCancel: () => void;
}

export const ProductEditForm = ({ tenantSlug, product, categories, unitsOfMeasure, onSuccess, onCancel }: ProductEditFormProps) => {
    const { update, updating, error, clearError } = useProducts(tenantSlug);

    const [formData, setFormData] = useState<ProductUpdatePayload>({
        name: product.name,
        sku: product.sku,
        barcode: product.barcode,
        description: product.description,
        category: product.category,
        unit_of_measure: product.unit_of_measure,
        product_type: product.product_type,
        sell_price: product.sell_price,
        cost_price: product.cost_price,
    });

    useEffect(() => { clearError(); }, [clearError]);

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        try {
            await update(product.id, formData);
            onSuccess();
        } catch (err) { }
    };

    return (
        <form className="cat-form" onSubmit={handleSubmit}>
            {error && <div className="cat-form-error-banner">{error.message}</div>}

            <div className="cat-form-section">
                <h3 className="cat-form-section-title">Basic Info</h3>
                <div className="cat-form-row">
                    <div className="cat-form-group" style={{ flex: 1 }}>
                        <label className="cat-label">Product Name *</label>
                        <input type="text" className="cat-input" value={formData.name} onChange={(e) => setFormData({ ...formData, name: e.target.value })} required />
                    </div>
                    <div className="cat-form-group" style={{ width: "200px" }}>
                        <label className="cat-label">SKU *</label>
                        <input type="text" className="cat-input" value={formData.sku} onChange={(e) => setFormData({ ...formData, sku: e.target.value })} required />
                    </div>
                </div>
            </div>

            <div className="cat-form-section">
                <h3 className="cat-form-section-title">Organization</h3>
                <div className="cat-form-row">
                    <div className="cat-form-group" style={{ flex: 1 }}>
                        <label className="cat-label">Category</label>
                        <select className="cat-input cat-select" value={formData.category || ""} onChange={(e) => setFormData({ ...formData, category: e.target.value || null })}>
                            <option value="">No Category</option>
                            {categories.map(c => <option key={c.id} value={c.id}>{c.name}</option>)}
                        </select>
                    </div>
                    <div className="cat-form-group" style={{ flex: 1 }}>
                        <label className="cat-label">Unit of Measure</label>
                        <select className="cat-input cat-select" value={formData.unit_of_measure || ""} onChange={(e) => setFormData({ ...formData, unit_of_measure: e.target.value || null })}>
                            <option value="">None</option>
                            {unitsOfMeasure.map(u => <option key={u.id} value={u.id}>{u.name} ({u.code})</option>)}
                        </select>
                    </div>
                </div>
            </div>

            <div className="cat-form-section">
                <h3 className="cat-form-section-title">Pricing</h3>
                <div className="cat-form-row">
                    <div className="cat-form-group" style={{ flex: 1 }}>
                        <label className="cat-label">Sell Price</label>
                        <DecimalInput value={formData.sell_price || "0.00"} onChange={(v) => setFormData({ ...formData, sell_price: v })} />
                    </div>
                    <div className="cat-form-group" style={{ flex: 1 }}>
                        <label className="cat-label">Cost Price</label>
                        <DecimalInput value={formData.cost_price || "0.00"} onChange={(v) => setFormData({ ...formData, cost_price: v })} />
                    </div>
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

export default ProductEditForm;