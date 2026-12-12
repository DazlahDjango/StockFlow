// frontend/src/components/suppliers/bankAccounts/BankAccountVerifyDialog.tsx

import type { SupplierBankAccountListItem } from "@/types/suppliers";
import { SupplierConfirmDialog } from "../common";

interface BankAccountVerifyDialogProps {
    account: SupplierBankAccountListItem | null;
    isOpen: boolean;
    onClose: () => void;
    onConfirm: () => void;
    isLoading?: boolean;
}

const BankAccountVerifyDialog = ({ account, isOpen, onClose, onConfirm, isLoading }: BankAccountVerifyDialogProps) => {
    if (!account) return null;

    return (
        <SupplierConfirmDialog
            isOpen={isOpen}
            onClose={onClose}
            onConfirm={onConfirm}
            title="Verify Bank Account"
            description={`Are you sure you want to mark "${account.account_name}" as verified? This will allow it to be used for payments.`}
            confirmLabel="Verify"
            isDestructive={false}
            isLoading={isLoading}
        />
    );
};

export default BankAccountVerifyDialog;