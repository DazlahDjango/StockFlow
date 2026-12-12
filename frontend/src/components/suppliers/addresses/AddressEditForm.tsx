// frontend/src/components/suppliers/addresses/AddressEditForm.tsx

import { useState } from "react";
import type { SupplierAddress, SupplierAddressUpdatePayload, SupplierAddressType } from "@/types/suppliers";
import { LuSave, LuX } from "react-icons/lu";

interface AddressEditFormProps {
    initialData: SupplierAddress;
    onSubmit: (payload: SupplierAddressUpdatePayload) => void;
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

const AddressEditForm = ({ initialData, onSubmit, onCancel, isSubmitting }: AddressEditFormProps) => {
    const [formData, setFormData] = useState<SupplierAddressUpdatePayload>({
        address_type: initialData.address_type,
        label: initialData.label,
        line1: initialData.line1,
        line2: initialData.line2,
        city: initialData.city,
        state: initialData.state,
        postal_code: initialData.postal_code,
        country: initialData.country,
        phone: initialData.phone,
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
                    <label>Address Type</label>
                    <select name="address_type" value={formData.address_type} onChange={handleChange} className="sup-input">
                        {ADDRESS_TYPES.map(t => <option key={t.value} value={t.value}>{t.label}</option>)}
                    </select>
                </div>
                <div className="sup-form__group">
                    <label>Label</label>
                    <input name="label" type="text" value={formData.label || ""} onChange={handleChange} className="sup-input" />
                </div>
            </div>

            <div className="sup-form__group">
                <label>Address Line 1</label>
                <input name="line1" type="text" required value={formData.line1 || ""} onChange={handleChange} className="sup-input" />
            </div>

            <div className="sup-form__group">
                <label>Address Line 2</label>
                <input name="line2" type="text" value={formData.line2 || ""} onChange={handleChange} className="sup-input" />
            </div>

            <div className="sup-form__row">
                <div className="sup-form__group">
                    <label>City</label>
                    <input name="city" type="text" required value={formData.city || ""} onChange={handleChange} className="sup-input" />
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
                    <label>Country</label>
                    <input name="country" type="text" required maxLength={2} value={formData.country || ""} onChange={handleChange} className="sup-input" />
                </div>
            </div>

            <div className="sup-form__group">
                <label>Phone</label>
                <input name="phone" type="tel" value={formData.phone || ""} onChange={handleChange} className="sup-input" />
            </div>

            <div className="sup-form__actions">
                <button type="button" className="sup-btn sup-btn--secondary" onClick={onCancel} disabled={isSubmitting}>
                    <LuX size={16} /> Cancel
                </button>
                <button type="submit" className="sup-btn sup-btn--primary" disabled={isSubmitting}>
                    <LuSave size={16} /> {isSubmitting ? "Saving..." : "Save Changes"}
                </button>
            </div>
        </form>
    );
};

export default AddressEditForm;