// frontend/src/components/suppliers/suppliers/SupplierEditForm.tsx

import { useState } from "react";
import type { Supplier, SupplierUpdatePayload } from "@/types/suppliers";
import { SUPPLIER_TYPE_OPTIONS, SUPPLIER_RISK_OPTIONS } from "@/utils/suppliers";

interface SupplierEditFormProps {
    initialData: Supplier;
    onSubmit: (payload: SupplierUpdatePayload) => void;
    isSubmitting?: boolean;
    onCancel: () => void;
}

const SupplierEditForm = ({ initialData, onSubmit, isSubmitting, onCancel }: SupplierEditFormProps) => {
    const [formData, setFormData] = useState<SupplierUpdatePayload>({
        name: initialData.name,
        email: initialData.email,
        phone: initialData.phone,
        type: initialData.type,
        risk_level: initialData.risk_level,
    });

    const handleChange = (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) => {
        const { name, value } = e.target;
        setFormData((prev) => ({ ...prev, [name]: value }));
    };

    const handleSubmit = (e: React.FormEvent) => {
        e.preventDefault();
        onSubmit(formData);
    };

    return (
        <form className="sup-form" onSubmit={handleSubmit}>
            <div className="sup-form__group">
                <label>Supplier Name</label>
                <input name="name" type="text" value={formData.name || ""} onChange={handleChange} className="sup-input" />
            </div>

            <div className="sup-form__row">
                <div className="sup-form__group">
                    <label>Email</label>
                    <input name="email" type="email" value={formData.email || ""} onChange={handleChange} className="sup-input" />
                </div>
                <div className="sup-form__group">
                    <label>Phone</label>
                    <input name="phone" type="text" value={formData.phone || ""} onChange={handleChange} className="sup-input" />
                </div>
            </div>

            <div className="sup-form__row">
                <div className="sup-form__group">
                    <label>Type</label>
                    <select name="type" value={formData.type} onChange={handleChange} className="sup-input">
                        {SUPPLIER_TYPE_OPTIONS.map(o => <option key={o.value} value={o.value}>{o.label}</option>)}
                    </select>
                </div>
                <div className="sup-form__group">
                    <label>Risk Level</label>
                    <select name="risk_level" value={formData.risk_level} onChange={handleChange} className="sup-input">
                        {SUPPLIER_RISK_OPTIONS.map(o => <option key={o.value} value={o.value}>{o.label}</option>)}
                    </select>
                </div>
            </div>

            <div className="sup-form__actions">
                <button type="button" className="sup-btn sup-btn--secondary" onClick={onCancel}>
                    Cancel
                </button>
                <button type="submit" className="sup-btn sup-btn--primary" disabled={isSubmitting}>
                    {isSubmitting ? "Saving..." : "Save Changes"}
                </button>
            </div>
        </form>
    );
};

export default SupplierEditForm;