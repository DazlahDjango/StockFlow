// frontend/src/components/suppliers/quotas/QuotaCard.tsx

import type { SupplierQuota } from "@/types/suppliers";
import QuotaUsageBar from "./QuotaUsageBar";
import { LuSettings2 } from "react-icons/lu";

interface QuotaCardProps {
    quota: SupplierQuota;
    onEditLimit?: () => void;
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

const QuotaCard = ({ quota, onEditLimit }: QuotaCardProps) => {
    return (
        <div className="sup-card sup-card--compact">
            <div className="sup-card__header sup-mb-4">
                <div className="sup-card__title-group">
                    <span className="sup-card__title">{QUOTA_LABELS[quota.key] || quota.key}</span>
                </div>
                {onEditLimit && (
                    <button type="button" className="sup-icon-btn" onClick={onEditLimit} title="Edit Limit">
                        <LuSettings2 size={16} />
                    </button>
                )}
            </div>

            <QuotaUsageBar used={quota.used} limit={quota.limit} />

            {quota.is_exceeded && (
                <div className="sup-text-danger sup-text-sm sup-mt-2 sup-font-medium">
                    Quota Exceeded
                </div>
            )}
        </div>
    );
};

export default QuotaCard;