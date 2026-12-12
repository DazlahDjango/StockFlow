// frontend/src/components/suppliers/bankAccounts/BankAccountDeleteDialog.tsx

import type { SupplierBankAccountListItem } from "@/types/suppliers";
import { SupplierConfirmDialog } from "../common";

interface BankAccountDeleteDialogProps {
    account: SupplierBankAccountListItem | null;
    isOpen: boolean;
    onClose: () => void;
    onConfirm: () => void;
    isLoading?: boolean;
}

const BankAccountDeleteDialog = ({ account, isOpen, onClose, onConfirm, isLoading }: BankAccountDeleteDialogProps) => {
    if (!account) return null;

    return (
        <SupplierConfirmDialog
            isOpen={isOpen}
            onClose={onClose}
            onConfirm={onConfirm}
            title="Delete Bank Account"
            description={`Are you sure you want to delete "${account.account_name}"? This action cannot be undone.`}
            confirmLabel="Delete"
            isDestructive={true}
            isLoading={isLoading}
        />
    );
};

export default BankAccountDeleteDialog;