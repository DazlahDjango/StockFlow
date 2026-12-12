// frontend/src/components/suppliers/bankAccounts/BankAccountTypeBadge.tsx

import type { SupplierBankAccountType } from "@/types/suppliers";

interface BankAccountTypeBadgeProps {
    type: SupplierBankAccountType;
}

const BANK_ACCOUNT_TYPE_LABELS: Record<SupplierBankAccountType, string> = {
    bank: "Bank Transfer",
    mobile_money: "Mobile Money",
    wallet: "Digital Wallet",
    other: "Other",
};

const BankAccountTypeBadge = ({ type }: BankAccountTypeBadgeProps) => {
    return (
        <span className="sup-badge sup-badge--type">
            {BANK_ACCOUNT_TYPE_LABELS[type] ?? type}
        </span>
    );
};

export default BankAccountTypeBadge;