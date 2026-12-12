// frontend/src/components/suppliers/bankAccounts/BankAccountCard.tsx

import type { SupplierBankAccountListItem } from "@/types/suppliers";
import BankAccountTypeBadge from "./BankAccountTypeBadge";
import BankAccountMaskedField from "./BankAccountMaskedField";
import { LuStar, LuShieldCheck, LuShieldAlert } from "react-icons/lu";

interface BankAccountCardProps {
    account: SupplierBankAccountListItem;
    onClick?: () => void;
}

const BankAccountCard = ({ account, onClick }: BankAccountCardProps) => {
    return (
        <div className={`sup-card sup-card--compact ${onClick ? "sup-card--interactive" : ""}`} onClick={onClick}>
            <div className="sup-card__header">
                <div className="sup-card__title-group">
                    <div className="sup-flex-align-center sup-gap-2">
                        <span className="sup-card__title">{account.account_name}</span>
                        {account.is_primary && <LuStar size={14} className="sup-text-warning" title="Primary Account" />}
                    </div>
                    <span className="sup-card__subtitle">{account.bank_name || "Unknown Bank"}</span>
                </div>
                <BankAccountTypeBadge type={account.account_type} />
            </div>

            <div className="sup-card__body sup-mt-2">
                <div className="sup-flex-align-center sup-justify-between">
                    <div className="sup-flex-align-center sup-gap-2">
                        <span className="sup-text-muted sup-text-sm">Account</span>
                        <BankAccountMaskedField field="account_number" value={account.masked_number} />
                    </div>
                    <div className={`sup-badge ${account.is_verified ? "sup-badge--success" : "sup-badge--warning"}`}>
                        {account.is_verified ? (
                            <><LuShieldCheck size={12} /> Verified</>
                        ) : (
                            <><LuShieldAlert size={12} /> Unverified</>
                        )}
                    </div>
                </div>
            </div>
        </div>
    );
};

export default BankAccountCard;