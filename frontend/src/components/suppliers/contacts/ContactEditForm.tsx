// frontend/src/components/suppliers/contacts/ContactEditForm.tsx

import { useState } from "react";
import type { SupplierContact, SupplierContactUpdatePayload, SupplierContactRole } from "@/types/suppliers";
import { LuSave, LuX } from "react-icons/lu";

interface ContactEditFormProps {
    initialData: SupplierContact;
    onSubmit: (payload: SupplierContactUpdatePayload) => void;
    onCancel: () => void;
    isSubmitting?: boolean;
}

const CONTACT_ROLES: { value: SupplierContactRole; label: string }[] = [
    { value: "primary", label: "Primary" },
    { value: "sales", label: "Sales" },
    { value: "accounts", label: "Accounts" },
    { value: "logistics", label: "Logistics" },
    { value: "technical", label: "Technical" },
    { value: "escalation", label: "Escalation" },
    { value: "other", label: "Other" },
];

const ContactEditForm = ({ initialData, onSubmit, onCancel, isSubmitting }: ContactEditFormProps) => {
    const [formData, setFormData] = useState<SupplierContactUpdatePayload>({
        name: initialData.name,
        role: initialData.role,
        title: initialData.title,
        department: initialData.department,
        email: initialData.email,
        phone: initialData.phone,
        mobile: initialData.mobile,
        notes: initialData.notes,
    });

    const handleChange = (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement | HTMLTextAreaElement>) => {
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
                    <label>Contact Name</label>
                    <input name="name" type="text" required value={formData.name || ""} onChange={handleChange} className="sup-input" />
                </div>
                <div className="sup-form__group">
                    <label>Role</label>
                    <select name="role" value={formData.role} onChange={handleChange} className="sup-input">
                        {CONTACT_ROLES.map(r => <option key={r.value} value={r.value}>{r.label}</option>)}
                    </select>
                </div>
            </div>

            <div className="sup-form__row">
                <div className="sup-form__group">
                    <label>Title</label>
                    <input name="title" type="text" value={formData.title || ""} onChange={handleChange} className="sup-input" />
                </div>
                <div className="sup-form__group">
                    <label>Department</label>
                    <input name="department" type="text" value={formData.department || ""} onChange={handleChange} className="sup-input" />
                </div>
            </div>

            <div className="sup-form__row">
                <div className="sup-form__group">
                    <label>Email</label>
                    <input name="email" type="email" value={formData.email || ""} onChange={handleChange} className="sup-input" />
                </div>
                <div className="sup-form__group">
                    <label>Phone</label>
                    <input name="phone" type="tel" value={formData.phone || ""} onChange={handleChange} className="sup-input" />
                </div>
            </div>

            <div className="sup-form__group">
                <label>Mobile</label>
                <input name="mobile" type="tel" value={formData.mobile || ""} onChange={handleChange} className="sup-input" />
            </div>

            <div className="sup-form__group">
                <label>Notes</label>
                <textarea name="notes" value={formData.notes || ""} onChange={handleChange} className="sup-input sup-input--textarea" rows={3} />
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

export default ContactEditForm;