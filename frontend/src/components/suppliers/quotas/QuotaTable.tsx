// frontend/src/components/suppliers/quotas/QuotaTable.tsx

import type { SupplierQuota } from "@/types/suppliers";
import QuotaUsageBar from "./QuotaUsageBar";
import { LuSettings2, LuRotateCcw } from "react-icons/lu";

interface QuotaTableProps {
    quotas: SupplierQuota[];
    onEditLimit?: (quota: SupplierQuota) => void;
    onReset?: (quota: SupplierQuota) => void;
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

const QuotaTable = ({ quotas, onEditLimit, onReset }: QuotaTableProps) => {
    return (
        <div className="sup-table-wrapper">
            <table className="sup-table">
                <thead>
                    <tr>
                        <th>Resource</th>
                        <th style={{ width: "40%" }}>Usage</th>
                        <th>Status</th>
                        <th className="sup-text-right">Actions</th>
                    </tr>
                </thead>
                <tbody>
                    {quotas.map((quota) => (
                        <tr key={quota.key}>
                            <td>
                                <span className="sup-table__name">{QUOTA_LABELS[quota.key] || quota.key}</span>
                            </td>
                            <td>
                                <QuotaUsageBar used={quota.used} limit={quota.limit} showText={false} />
                                <div className="sup-text-xs sup-text-muted sup-mt-1">
                                    {quota.used} / {quota.limit}
                                </div>
                            </td>
                            <td>
                                {quota.is_exceeded ? (
                                    <span className="sup-badge sup-badge--danger">Exceeded</span>
                                ) : (
                                    <span className="sup-badge sup-badge--success">Healthy</span>
                                )}
                            </td>
                            <td className="sup-text-right">
                                <div className="sup-table__actions">
                                    {onReset && (
                                        <button type="button" className="sup-icon-btn" onClick={() => onReset(quota)} title="Reset Usage">
                                            <LuRotateCcw size={16} />
                                        </button>
                                    )}
                                    {onEditLimit && (
                                        <button type="button" className="sup-icon-btn" onClick={() => onEditLimit(quota)} title="Edit Limit">
                                            <LuSettings2 size={16} />
                                        </button>
                                    )}
                                </div>
                            </td>
                        </tr>
                    ))}
                </tbody>
            </table>
        </div>
    );
};

export default QuotaTable;