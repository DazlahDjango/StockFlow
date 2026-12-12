// frontend/src/components/suppliers/addresses/AddressCreateForm.tsx

import { useState } from "react";
import type { SupplierAddressCreatePayload, SupplierAddressType } from "@/types/suppliers";
import { LuSave, LuX } from "react-icons/lu";

interface AddressCreateFormProps {
    onSubmit: (payload: SupplierAddressCreatePayload) => void;
    onCancel: () => void;
    isSubmitting?: boolean;
}

const ADDRESS_TYPES: { value: SupplierAddressType; label: string }[] = [
    { value: "billing", label: "Billing" },
    { value: "shipping", label: "Shipping" },
    { value: "registered", label: "Registered" },
    { value: "warehouse", label: "Warehouse" },
    { value: "returns", label: "Returns" },
    { value: "other", label: "Other" },
];

const AddressCreateForm = ({ onSubmit, onCancel, isSubmitting }: AddressCreateFormProps) => {
    const [formData, setFormData] = useState<SupplierAddressCreatePayload>({
        address_type: "billing",
        line1: "",
        city: "",
        country: "KE",
        is_default: false,
    });

    const handleChange = (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) => {
        const { name, value, type } = e.target;
        const checked = (e.target as HTMLInputElement).checked;
        setFormData((prev) => ({
            ...prev,
            [name]: type === "checkbox" ? checked : value,
        }));
    };

    const handleSubmit = (e: React.FormEvent) => {
        e.preventDefault();
        onSubmit(formData);
    };

    return (
        <form className="sup-form" onSubmit={handleSubmit}>
            <div className="sup-form__row">
                <div className="sup-form__group">
                    <label>Address Type</label>
                    <select name="address_type" value={formData.address_type} onChange={handleChange} className="sup-input">
                        {ADDRESS_TYPES.map(t => <option key={t.value} value={t.value}>{t.label}</option>)}
                    </select>
                </div>
                <div className="sup-form__group">
                    <label>Label (Optional)</label>
                    <input name="label" type="text" value={formData.label || ""} onChange={handleChange} className="sup-input" placeholder="e.g. Head Office" />
                </div>
            </div>

            <div className="sup-form__group">
                <label>Address Line 1 *</label>
                <input name="line1" type="text" required value={formData.line1} onChange={handleChange} className="sup-input" />
            </div>

            <div className="sup-form__group">
                <label>Address Line 2</label>
                <input name="line2" type="text" value={formData.line2 || ""} onChange={handleChange} className="sup-input" />
            </div>

            <div className="sup-form__row">
                <div className="sup-form__group">
                    <label>City *</label>
                    <input name="city" type="text" required value={formData.city} onChange={handleChange} className="sup-input" />
                </div>
                <div className="sup-form__group">
                    <label>State / Province</label>
                    <input name="state" type="text" value={formData.state || ""} onChange={handleChange} className="sup-input" />
                </div>
            </div>

            <div className="sup-form__row">
                <div className="sup-form__group">
                    <label>Postal Code</label>
                    <input name="postal_code" type="text" value={formData.postal_code || ""} onChange={handleChange} className="sup-input" />
                </div>
                <div className="sup-form__group">
                    <label>Country *</label>
                    <input name="country" type="text" required maxLength={2} value={formData.country} onChange={handleChange} className="sup-input" placeholder="e.g. KE" />
                </div>
            </div>

            <div className="sup-form__group">
                <label>Phone</label>
                <input name="phone" type="tel" value={formData.phone || ""} onChange={handleChange} className="sup-input" />
            </div>

            <div className="sup-checkbox sup-mt-2">
                <input type="checkbox" name="is_default" checked={formData.is_default || false} onChange={handleChange} />
                <label>Set as default address for this type</label>
            </div>

            <div className="sup-form__actions">
                <button type="button" className="sup-btn sup-btn--secondary" onClick={onCancel} disabled={isSubmitting}>
                    <LuX size={16} /> Cancel
                </button>
                <button type="submit" className="sup-btn sup-btn--primary" disabled={isSubmitting}>
                    <LuSave size={16} /> {isSubmitting ? "Saving..." : "Save Address"}
                </button>
            </div>
        </form>
    );
};

export default AddressCreateForm;