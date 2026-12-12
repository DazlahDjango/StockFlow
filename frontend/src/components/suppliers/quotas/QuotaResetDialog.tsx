// frontend/src/components/suppliers/quotas/QuotaResetDialog.tsx

import type { SupplierQuota } from "@/types/suppliers";
import { SupplierConfirmDialog } from "../common";

interface QuotaResetDialogProps {
    quota: SupplierQuota | null;
    isOpen: boolean;
    onClose: () => void;
    onConfirm: () => void;
    isLoading?: boolean;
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

const QuotaResetDialog = ({ quota, isOpen, onClose, onConfirm, isLoading }: QuotaResetDialogProps) => {
    if (!quota) return null;

    return (
        <SupplierConfirmDialog
            isOpen={isOpen}
            onClose={onClose}
            onConfirm={onConfirm}
            title="Reset Quota Usage"
            description={`Are you sure you want to reset the usage counter for "${QUOTA_LABELS[quota.key] || quota.key}" to zero? This is usually only done for maintenance purposes.`}
            confirmLabel="Reset Usage"
            isDestructive={true}
            isLoading={isLoading}
        />
    );
};

export default QuotaResetDialog;