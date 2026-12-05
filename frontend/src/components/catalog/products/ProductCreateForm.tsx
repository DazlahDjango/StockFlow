// frontend/src/components/catalog/products/ProductCreateForm.tsx

import { useState } from "react";
import type { ProductCreatePayload, Category, UnitOfMeasure } from "@/types/catalog";
import { useProducts } from "@/hooks/catalog";
import { Loader2 } from "lucide-react";
import { DecimalInput } from "../common";

export interface ProductCreateFormProps {
    tenantSlug: string;
    categories: Category[];
    unitsOfMeasure: UnitOfMeasure[];
    onSuccess: () => void;
    onCancel: () => void;
}

export const ProductCreateForm = ({ tenantSlug, categories, unitsOfMeasure, onSuccess, onCancel }: ProductCreateFormProps) => {
    const { create, creating, error, clearError } = useProducts(tenantSlug);

    const [formData, setFormData] = useState<ProductCreatePayload>({
        name: "",
        sku: "",
        barcode: "",
        description: "",
        product_type: "goods",
        status: "draft",
        is_stock_tracked: true,
        is_purchasable: true,
        is_sellable: true,
        cost_price: "0.00",
        sell_price: "0.00",
        currency: "KES",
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
                <div className="cat-form-row">
                    <div className="cat-form-group" style={{ flex: 1 }}>
                        <label className="cat-label">Barcode</label>
                        <input type="text" className="cat-input" value={formData.barcode} onChange={(e) => setFormData({ ...formData, barcode: e.target.value })} />
                    </div>
                    <div className="cat-form-group" style={{ width: "200px" }}>
                        <label className="cat-label">Type</label>
                        <select className="cat-input cat-select" value={formData.product_type} onChange={(e) => setFormData({ ...formData, product_type: e.target.value as any })}>
                            <option value="goods">Goods</option>
                            <option value="service">Service</option>
                            <option value="digital">Digital</option>
                        </select>
                    </div>
                </div>
                <div className="cat-form-group">
                    <label className="cat-label">Description</label>
                    <textarea className="cat-input cat-textarea" value={formData.description} onChange={(e) => setFormData({ ...formData, description: e.target.value })} rows={3} />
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
                <button type="button" className="cat-btn cat-btn-secondary" onClick={onCancel} disabled={creating}>Cancel</button>
                <button type="submit" className="cat-btn cat-btn-primary" disabled={creating}>
                    {creating ? <Loader2 size={16} className="cat-spin" /> : "Create Product"}
                </button>
            </div>
        </form>
    );
};

export default ProductCreateForm;