// frontend/src/components/suppliers/quotas/QuotaSnapshot.tsx

import type { SupplierQuotaSnapshotEntry } from "@/types/suppliers";
import QuotaUsageBar from "./QuotaUsageBar";

interface QuotaSnapshotProps {
    snapshot: SupplierQuotaSnapshotEntry[];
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

const QuotaSnapshot = ({ snapshot }: QuotaSnapshotProps) => {
    if (!snapshot || snapshot.length === 0) return null;

    return (
        <div className="sup-panel">
            <h3 className="sup-panel__title">Quota Snapshot</h3>
            <div className="sup-quota-snapshot">
                {snapshot.map((entry) => (
                    <div key={entry.key} className="sup-quota-snapshot__item">
                        <div className="sup-quota-snapshot__header">
                            <span className="sup-quota-snapshot__label">{QUOTA_LABELS[entry.key] || entry.key}</span>
                            {entry.is_exceeded && <span className="sup-badge sup-badge--danger sup-badge--sm">Exceeded</span>}
                        </div>
                        <QuotaUsageBar used={entry.used} limit={entry.limit} />
                    </div>
                ))}
            </div>
        </div>
    );
};

export default QuotaSnapshot;