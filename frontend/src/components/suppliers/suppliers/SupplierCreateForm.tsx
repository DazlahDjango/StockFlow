// frontend/src/components/suppliers/suppliers/SupplierCreateForm.tsx

import { useState } from "react";
import type { SupplierCreatePayload } from "@/types/suppliers";
import { SUPPLIER_TYPE_OPTIONS, SUPPLIER_RISK_OPTIONS, SUPPLIER_PAYMENT_OPTIONS } from "@/utils/suppliers";

interface SupplierCreateFormProps {
    onSubmit: (payload: SupplierCreatePayload) => void;
    isSubmitting?: boolean;
}

const SupplierCreateForm = ({ onSubmit, isSubmitting }: SupplierCreateFormProps) => {
    const [formData, setFormData] = useState<SupplierCreatePayload>({
        name: "",
        code: "",
        type: "distributor",
        risk_level: "low",
        payment_term: "net_30",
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
            <div className="sup-form__row">
                <div className="sup-form__group">
                    <label htmlFor="name">Supplier Name *</label>
                    <input id="name" name="name" type="text" required value={formData.name} onChange={handleChange} className="sup-input" />
                </div>
                <div className="sup-form__group">
                    <label htmlFor="code">Supplier Code *</label>
                    <input id="code" name="code" type="text" required value={formData.code} onChange={handleChange} className="sup-input" />
                </div>
            </div>

            <div className="sup-form__row">
                <div className="sup-form__group">
                    <label htmlFor="email">Email</label>
                    <input id="email" name="email" type="email" value={formData.email || ""} onChange={handleChange} className="sup-input" />
                </div>
                <div className="sup-form__group">
                    <label htmlFor="phone">Phone</label>
                    <input id="phone" name="phone" type="text" value={formData.phone || ""} onChange={handleChange} className="sup-input" />
                </div>
            </div>

            <div className="sup-form__row">
                <div className="sup-form__group">
                    <label>Type</label>
                    <select name="type" value={formData.type} onChange={handleChange} className="sup-input">
                        {SUPPLIER_TYPE_OPTIONS.map((o: { value: string; label: string }) => <option key={o.value} value={o.value}>{o.label}</option>)}
                    </select>
                </div>
                <div className="sup-form__group">
                    <label>Risk Level</label>
                    <select name="risk_level" value={formData.risk_level} onChange={handleChange} className="sup-input">
                        {SUPPLIER_RISK_OPTIONS.map((o: { value: string; label: string }) => <option key={o.value} value={o.value}>{o.label}</option>)}
                    </select>
                </div>
                <div className="sup-form__group">
                    <label>Payment Terms</label>
                    <select name="payment_term" value={formData.payment_term} onChange={handleChange} className="sup-input">
                        {SUPPLIER_PAYMENT_OPTIONS.map((o: { value: string; label: string }) => <option key={o.value} value={o.value}>{o.label}</option>)}
                    </select>
                </div>
            </div>

            <div className="sup-form__actions">
                <button type="submit" className="sup-btn sup-btn--primary" disabled={isSubmitting}>
                    {isSubmitting ? "Creating..." : "Create Supplier"}
                </button>
            </div>
        </form>
    );
};

export default SupplierCreateForm;