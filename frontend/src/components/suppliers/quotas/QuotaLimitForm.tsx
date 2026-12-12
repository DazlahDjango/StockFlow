// frontend/src/components/suppliers/quotas/QuotaLimitForm.tsx

import { useState } from "react";
import type { SupplierQuota } from "@/types/suppliers";
import { LuSave, LuX } from "react-icons/lu";

interface QuotaLimitFormProps {
    quota: SupplierQuota;
    onSubmit: (limit: number) => void;
    onCancel: () => void;
    isSubmitting?: boolean;
}

const QUOTA_LABELS: Record<string, string> = {
    max_suppliers: "Suppliers",
    max_contacts_per_supplier: "Contacts per Supplier",
    max_addresses_per_supplier: "Addresses per Supplier",
    max_documents_per_supplier: "Documents per Supplier",
    max_bank_accounts_per_supplier: "Bank Accounts per Supplier",
    max_categories: "Categories",
    max_notes_per_supplier: "Notes per Supplier",
    max_storage_mb: "Storage (MB)",
};

const QuotaLimitForm = ({ quota, onSubmit, onCancel, isSubmitting }: QuotaLimitFormProps) => {
    const [limit, setLimit] = useState<number>(quota.limit);

    const handleSubmit = (e: React.FormEvent) => {
        e.preventDefault();
        onSubmit(limit);
    };

    return (
        <form className="sup-form" onSubmit={handleSubmit}>
            <div className="sup-form__group">
                <label>Resource</label>
                <input type="text" className="sup-input" value={QUOTA_LABELS[quota.key] || quota.key} disabled />
            </div>
            <div className="sup-form__group">
                <label>Current Usage</label>
                <input type="text" className="sup-input" value={quota.used} disabled />
            </div>
            <div className="sup-form__group">
                <label>New Maximum Limit *</label>
                <input
                    type="number"
                    required
                    min={quota.used}
                    value={limit}
                    onChange={(e) => setLimit(parseInt(e.target.value, 10) || 0)}
                    className="sup-input"
                />
                <span className="sup-text-sm sup-text-muted sup-mt-1">Limit cannot be set lower than current usage.</span>
            </div>

            <div className="sup-form__actions">
                <button type="button" className="sup-btn sup-btn--secondary" onClick={onCancel} disabled={isSubmitting}>
                    <LuX size={16} /> Cancel
                </button>
                <button type="submit" className="sup-btn sup-btn--primary" disabled={isSubmitting}>
                    <LuSave size={16} /> {isSubmitting ? "Saving..." : "Update Limit"}
                </button>
            </div>
        </form>
    );
};

export default QuotaLimitForm;