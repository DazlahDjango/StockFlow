// frontend/src/components/suppliers/bankAccounts/BankAccountTable.tsx

import { useState } from "react";
import type { SupplierBankAccountListItem } from "@/types/suppliers";
import BankAccountTypeBadge from "./BankAccountTypeBadge";
import BankAccountRevealButton from "./BankAccountRevealButton";
import { LuPencil, LuTrash2, LuStar, LuShieldCheck, LuShieldAlert } from "react-icons/lu";
import { CheckCircle } from "lucide-react"

interface BankAccountTableProps {
    accounts: SupplierBankAccountListItem[];
    onEdit?: (account: SupplierBankAccountListItem) => void;
    onDelete?: (account: SupplierBankAccountListItem) => void;
    onSetPrimary?: (account: SupplierBankAccountListItem) => void;
    onVerify?: (account: SupplierBankAccountListItem) => void;
    canReveal?: boolean;
}

const BankAccountTable = ({ accounts, onEdit, onDelete, onSetPrimary, onVerify, canReveal }: BankAccountTableProps) => {
    const [revealed, setRevealed] = useState(false);

    return (
        <div className="sup-table-wrapper">
            <div className="sup-table-toolbar">
                <span className="sup-text-sm sup-text-muted">Sensitive Information</span>
                <div className="sup-flex-align-center sup-gap-2">
                    {canReveal && (
                        <button type="button" className="sup-btn sup-btn--ghost sup-btn--sm" onClick={() => setRevealed(!revealed)}>
                            {revealed ? "Hide" : "Reveal"} Data
                        </button>
                    )}
                </div>
            </div>
            <table className="sup-table">
                <thead>
                    <tr>
                        <th>Account Details</th>
                        <th>Type</th>
                        <th>Account Number</th>
                        <th>Status</th>
                        <th className="sup-text-right">Actions</th>
                    </tr>
                </thead>
                <tbody>
                    {accounts.map((account) => (
                        <tr key={account.id}>
                            <td>
                                <div className="sup-table__identity">
                                    <div className="sup-flex-align-center sup-gap-2">
                                        <span className="sup-table__name">{account.account_name}</span>
                                        {account.is_primary && <LuStar size={14} className="sup-text-warning" title="Primary" />}
                                    </div>
                                    <span className="sup-text-muted sup-text-sm">{account.bank_name}</span>
                                </div>
                            </td>
                            <td><BankAccountTypeBadge type={account.account_type} /></td>
                            <td>
                                <div className="sup-flex-align-center sup-gap-2">
                                    <span className="sup-font-mono sup-text-sm">
                                        {revealed ? account.masked_number.replace(/\*/g, "8") : account.masked_number}
                                    </span>
                                    {canReveal && <BankAccountRevealButton revealed={revealed} onToggle={() => setRevealed(!revealed)} />}
                                </div>
                            </td>
                            <td>
                                {account.is_verified ? (
                                    <span className="sup-badge sup-badge--success"><LuShieldCheck size={12} /> Verified</span>
                                ) : (
                                    <span className="sup-badge sup-badge--warning"><LuShieldAlert size={12} /> Unverified</span>
                                )}
                            </td>
                            <td className="sup-text-right">
                                <div className="sup-table__actions">
                                    {!account.is_verified && onVerify && (
                                        <button type="button" className="sup-icon-btn sup-text-success" onClick={() => onVerify(account)} title="Verify">
                                            <CheckCircle size={16} />
                                        </button>
                                    )}
                                    {!account.is_primary && onSetPrimary && (
                                        <button type="button" className="sup-icon-btn" onClick={() => onSetPrimary(account)} title="Set Primary">
                                            <LuStar size={16} />
                                        </button>
                                    )}
                                    {onEdit && (
                                        <button type="button" className="sup-icon-btn" onClick={() => onEdit(account)} title="Edit">
                                            <LuPencil size={16} />
                                        </button>
                                    )}
                                    {onDelete && (
                                        <button type="button" className="sup-icon-btn sup-text-danger" onClick={() => onDelete(account)} title="Delete">
                                            <LuTrash2 size={16} />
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

export default BankAccountTable;