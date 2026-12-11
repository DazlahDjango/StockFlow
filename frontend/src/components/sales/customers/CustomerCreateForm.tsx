// frontend/src/components/sales/customers/CustomerCreateForm.tsx

import { useState } from "react";
import { SalesFormField, SalesFormActions } from "../common";
import { useCustomers } from "@/hooks/sales";
import type { CustomerCreatePayload, CustomerType, CustomerTier } from "@/types/sales";

interface CustomerCreateFormProps {
    tenantSlug: string;
    onSuccess: () => void;
    onCancel: () => void;
}

export const CustomerCreateForm = ({ tenantSlug, onSuccess, onCancel }: CustomerCreateFormProps) => {
    const { create } = useCustomers(tenantSlug);
    const [isSubmitting, setIsSubmitting] = useState(false);
    const [error, setError] = useState<string | null>(null);
    const [formData, setFormData] = useState<CustomerCreatePayload>({
        name: "",
        company_name: "",
        email: "",
        phone: "",
        customer_type: "individual",
        tier: "standard",
        currency: "KES",
    });

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        setIsSubmitting(true);
        setError(null);
        try {
            await create(formData);
            onSuccess();
        } catch (err: any) {
            setError(err.message || "Failed to create customer.");
        } finally {
            setIsSubmitting(false);
        }
    };

    return (
        <form onSubmit={handleSubmit} className="sls-form">
            {error && <div className="sls-alert sls-alert-error">{error}</div>}

            <div className="sls-form-row">
                <SalesFormField label="Customer Name" required>
                    <input type="text" className="sls-input" required value={formData.name} onChange={(e) => setFormData({ ...formData, name: e.target.value })} />
                </SalesFormField>
                <SalesFormField label="Company Name">
                    <input type="text" className="sls-input" value={formData.company_name} onChange={(e) => setFormData({ ...formData, company_name: e.target.value })} />
                </SalesFormField>
            </div>

            <div className="sls-form-row">
                <SalesFormField label="Customer Type">
                    <select className="sls-select" value={formData.customer_type} onChange={(e) => setFormData({ ...formData, customer_type: e.target.value as CustomerType })}>
                        <option value="individual">Individual</option>
                        <option value="business">Business</option>
                        <option value="government">Government</option>
                        <option value="non_profit">Non-Profit</option>
                    </select>
                </SalesFormField>
                <SalesFormField label="Tier">
                    <select className="sls-select" value={formData.tier} onChange={(e) => setFormData({ ...formData, tier: e.target.value as CustomerTier })}>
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
                    <input type="email" className="sls-input" value={formData.email} onChange={(e) => setFormData({ ...formData, email: e.target.value })} />
                </SalesFormField>
                <SalesFormField label="Phone Number">
                    <input type="tel" className="sls-input" value={formData.phone} onChange={(e) => setFormData({ ...formData, phone: e.target.value })} />
                </SalesFormField>
            </div>

            <SalesFormActions
                submitLabel="Create Customer"
                onCancel={onCancel}
                isSubmitting={isSubmitting}
                isDirty={formData.name.length > 0}
            />
        </form>
    );
};

export default CustomerCreateForm;