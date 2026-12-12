// frontend/src/components/suppliers/bankAccounts/BankAccountList.tsx

import type { SupplierBankAccountListItem } from "@/types/suppliers";
import BankAccountCard from "./BankAccountCard";
import BankAccountTable from "./BankAccountTable";
import { SupplierEmptyState, SupplierLoadingSkeleton } from "../common";
import { LuLandmark } from "react-icons/lu";

interface BankAccountListProps {
    accounts: SupplierBankAccountListItem[];
    viewMode?: "table" | "grid";
    loading?: boolean;
    canReveal?: boolean;
    onEdit?: (account: SupplierBankAccountListItem) => void;
    onDelete?: (account: SupplierBankAccountListItem) => void;
    onSetPrimary?: (account: SupplierBankAccountListItem) => void;
    onVerify?: (account: SupplierBankAccountListItem) => void;
    onCreateClick?: () => void;
}

const BankAccountList = ({
    accounts,
    viewMode = "table",
    loading = false,
    canReveal = false,
    onEdit,
    onDelete,
    onSetPrimary,
    onVerify,
    onCreateClick
}: BankAccountListProps) => {
    if (loading) {
        return <SupplierLoadingSkeleton type={viewMode === "table" ? "table" : "card"} rows={3} />;
    }

    if (accounts.length === 0) {
        return (
            <SupplierEmptyState
                icon={<LuLandmark size={32} />}
                title="No bank accounts"
                description="Add banking details to pay this supplier."
                action={
                    <button type="button" className="sup-btn sup-btn--primary" onClick={onCreateClick}>
                        Add Bank Account
                    </button>
                }
            />
        );
    }

    return (
        <div className="sup-list">
            {viewMode === "table" ? (
                <BankAccountTable
                    accounts={accounts}
                    onEdit={onEdit}
                    onDelete={onDelete}
                    onSetPrimary={onSetPrimary}
                    onVerify={onVerify}
                    canReveal={canReveal}
                />
            ) : (
                <div className="sup-grid">
                    {accounts.map((account) => (
                        <BankAccountCard key={account.id} account={account} />
                    ))}
                </div>
            )}
        </div>
    );
};

export default BankAccountList;