// frontend/src/components/sales/customers/CustomerContactCreateForm.tsx

import { useState } from "react";
import { SalesFormField, SalesFormActions } from "../common";
import { useCustomerContacts } from "@/hooks/sales";
import type { CustomerContactCreatePayload, CustomerContactType } from "@/types/sales";

interface CustomerContactCreateFormProps {
    tenantSlug: string;
    customerId: string;
    onSuccess: () => void;
    onCancel: () => void;
}

export const CustomerContactCreateForm = ({ tenantSlug, customerId, onSuccess, onCancel }: CustomerContactCreateFormProps) => {
    const { create } = useCustomerContacts(tenantSlug);
    const [isSubmitting, setIsSubmitting] = useState(false);
    const [error, setError] = useState<string | null>(null);
    const [formData, setFormData] = useState<CustomerContactCreatePayload>({
        customer_id: customerId,
        first_name: "",
        last_name: "",
        email: "",
        phone: "",
        contact_type: "general",
    });

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        setIsSubmitting(true);
        setError(null);
        try {
            await create(formData);
            onSuccess();
        } catch (err: any) {
            setError(err.message || "Failed to create contact.");
        } finally {
            setIsSubmitting(false);
        }
    };

    return (
        <form onSubmit={handleSubmit} className="sls-form">
            {error && <div className="sls-alert sls-alert-error">{error}</div>}

            <div className="sls-form-row">
                <SalesFormField label="First Name" required>
                    <input type="text" className="sls-input" required value={formData.first_name} onChange={(e) => setFormData({ ...formData, first_name: e.target.value })} />
                </SalesFormField>
                <SalesFormField label="Last Name">
                    <input type="text" className="sls-input" value={formData.last_name} onChange={(e) => setFormData({ ...formData, last_name: e.target.value })} />
                </SalesFormField>
            </div>

            <div className="sls-form-row">
                <SalesFormField label="Contact Type">
                    <select className="sls-select" value={formData.contact_type} onChange={(e) => setFormData({ ...formData, contact_type: e.target.value as CustomerContactType })}>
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
                    <input type="email" className="sls-input" value={formData.email} onChange={(e) => setFormData({ ...formData, email: e.target.value })} />
                </SalesFormField>
                <SalesFormField label="Phone Number">
                    <input type="tel" className="sls-input" value={formData.phone} onChange={(e) => setFormData({ ...formData, phone: e.target.value })} />
                </SalesFormField>
            </div>

            <SalesFormActions
                submitLabel="Add Contact"
                onCancel={onCancel}
                isSubmitting={isSubmitting}
                isDirty={formData.first_name.length > 0}
            />
        </form>
    );
};

export default CustomerContactCreateForm;