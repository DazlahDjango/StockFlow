// frontend/src/components/sales/customers/CustomerContactEditForm.tsx

import { useState } from "react";
import { SalesFormField, SalesFormActions } from "../common";
import { useCustomerContacts } from "@/hooks/sales";
import type { CustomerContact, CustomerContactUpdatePayload, CustomerContactType } from "@/types/sales";

interface CustomerContactEditFormProps {
    tenantSlug: string;
    contact: CustomerContact;
    onSuccess: () => void;
    onCancel: () => void;
}

export const CustomerContactEditForm = ({ tenantSlug, contact, onSuccess, onCancel }: CustomerContactEditFormProps) => {
    const { update } = useCustomerContacts(tenantSlug);
    const [isSubmitting, setIsSubmitting] = useState(false);
    const [isDirty, setIsDirty] = useState(false);
    const [error, setError] = useState<string | null>(null);
    const [formData, setFormData] = useState<CustomerContactUpdatePayload>({
        first_name: contact.first_name,
        last_name: contact.last_name,
        email: contact.email,
        phone: contact.phone,
        contact_type: contact.contact_type,
        is_primary: contact.is_primary,
        is_active: contact.is_active,
    });

    const handleChange = (field: keyof CustomerContactUpdatePayload, value: any) => {
        setFormData((prev) => ({ ...prev, [field]: value }));
        setIsDirty(true);
    };

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        setIsSubmitting(true);
        setError(null);
        try {
            await update(contact.id, formData);
            onSuccess();
        } catch (err: any) {
            setError(err.message || "Failed to update contact.");
        } finally {
            setIsSubmitting(false);
        }
    };

    return (
        <form onSubmit={handleSubmit} className="sls-form">
            {error && <div className="sls-alert sls-alert-error">{error}</div>}

            <div className="sls-form-row">
                <SalesFormField label="First Name" required>
                    <input type="text" className="sls-input" required value={formData.first_name} onChange={(e) => handleChange("first_name", e.target.value)} />
                </SalesFormField>
                <SalesFormField label="Last Name">
                    <input type="text" className="sls-input" value={formData.last_name} onChange={(e) => handleChange("last_name", e.target.value)} />
                </SalesFormField>
            </div>

            <div className="sls-form-row">
                <SalesFormField label="Contact Type">
                    <select className="sls-select" value={formData.contact_type} onChange={(e) => handleChange("contact_type", e.target.value as CustomerContactType)}>
                        <option value="general">General</option>
                        <option value="primary">Primary</option>
                        <option value="billing">Billing</option>
                        <option value="shipping">Shipping</option>
                        <option value="technical">Technical</option>
                    </select>
                </SalesFormField>
            </div>

            <div className="sls-form-row">
                <SalesFormField label="Email Address">
                    <input type="email" className="sls-input" value={formData.email} onChange={(e) => handleChange("email", e.target.value)} />
                </SalesFormField>
                <SalesFormField label="Phone Number">
                    <input type="tel" className="sls-input" value={formData.phone} onChange={(e) => handleChange("phone", e.target.value)} />
                </SalesFormField>
            </div>

            <SalesFormActions
                submitLabel="Save Changes"
                onCancel={onCancel}
                isSubmitting={isSubmitting}
                isDirty={isDirty}
            />
        </form>
    );
};

export default CustomerContactEditForm;