// frontend/src/components/sales/customers/CustomerEditForm.tsx

import { useState } from "react";
import { SalesFormField, SalesFormActions } from "../common";
import { useCustomers } from "@/hooks/sales";
import type { Customer, CustomerUpdatePayload, CustomerType, CustomerTier } from "@/types/sales";

interface CustomerEditFormProps {
    tenantSlug: string;
    customer: Customer;
    onSuccess: () => void;
    onCancel: () => void;
}

export const CustomerEditForm = ({ tenantSlug, customer, onSuccess, onCancel }: CustomerEditFormProps) => {
    const { update } = useCustomers(tenantSlug);
    const [isSubmitting, setIsSubmitting] = useState(false);
    const [isDirty, setIsDirty] = useState(false);
    const [error, setError] = useState<string | null>(null);
    const [formData, setFormData] = useState<CustomerUpdatePayload>({
        name: customer.name,
        company_name: customer.company_name,
        email: customer.email,
        phone: customer.phone,
        customer_type: customer.customer_type,
        tier: customer.tier,
    });

    const handleChange = (field: keyof CustomerUpdatePayload, value: any) => {
        setFormData((prev) => ({ ...prev, [field]: value }));
        setIsDirty(true);
    };

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        setIsSubmitting(true);
        setError(null);
        try {
            await update(customer.id, formData);
            onSuccess();
        } catch (err: any) {
            setError(err.message || "Failed to update customer.");
        } finally {
            setIsSubmitting(false);
        }
    };

    return (
        <form onSubmit={handleSubmit} className="sls-form">
            {error && <div className="sls-alert sls-alert-error">{error}</div>}

            <div className="sls-form-row">
                <SalesFormField label="Customer Name" required>
                    <input type="text" className="sls-input" required value={formData.name} onChange={(e) => handleChange("name", e.target.value)} />
                </SalesFormField>
                <SalesFormField label="Company Name">
                    <input type="text" className="sls-input" value={formData.company_name} onChange={(e) => handleChange("company_name", e.target.value)} />
                </SalesFormField>
            </div>

            <div className="sls-form-row">
                <SalesFormField label="Customer Type">
                    <select className="sls-select" value={formData.customer_type} onChange={(e) => handleChange("customer_type", e.target.value as CustomerType)}>
                        <option value="individual">Individual</option>
                        <option value="business">Business</option>
                        <option value="government">Government</option>
                        <option value="non_profit">Non-Profit</option>
                    </select>
                </SalesFormField>
                <SalesFormField label="Tier">
                    <select className="sls-select" value={formData.tier} onChange={(e) => handleChange("tier", e.target.value as CustomerTier)}>
                        <option value="standard">Standard</option>
                        <option value="silver">Silver</option>
                        <option value="gold">Gold</option>
                        <option value="platinum">Platinum</option>
                        <option value="vip">VIP</option>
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

export default CustomerEditForm;