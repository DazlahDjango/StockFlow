// frontend/src/components/suppliers/bankAccounts/BankAccountPrimaryToggle.tsx

import { LuStar } from "react-icons/lu";

interface BankAccountPrimaryToggleProps {
    isPrimary: boolean;
    onToggle: () => void;
    isLoading?: boolean;
}

const BankAccountPrimaryToggle = ({ isPrimary, onToggle, isLoading }: BankAccountPrimaryToggleProps) => {
    return (
        <button
            type="button"
            className={`sup-btn ${isPrimary ? "sup-btn--secondary" : "sup-btn--ghost"}`}
            onClick={onToggle}
            disabled={isPrimary || isLoading}
            title={isPrimary ? "This is the primary bank account" : "Set as primary account"}
        >
            <LuStar size={16} className={isPrimary ? "sup-text-warning" : "sup-text-muted"} />
            {isPrimary ? "Primary Account" : "Set as Primary"}
        </button>
    );
};

export default BankAccountPrimaryToggle;