// frontend/src/components/suppliers/bankAccounts/BankAccountCreateForm.tsx

import { useState } from "react";
import type { SupplierBankAccountCreatePayload, SupplierBankAccountType } from "@/types/suppliers";
import { LuSave, LuX } from "react-icons/lu";

interface BankAccountCreateFormProps {
    onSubmit: (payload: SupplierBankAccountCreatePayload) => void;
    onCancel: () => void;
    isSubmitting?: boolean;
}

const ACCOUNT_TYPES: { value: SupplierBankAccountType; label: string }[] = [
    { value: "bank", label: "Bank Transfer" },
    { value: "mobile_money", label: "Mobile Money" },
    { value: "wallet", label: "Digital Wallet" },
    { value: "other", label: "Other" },
];

const BankAccountCreateForm = ({ onSubmit, onCancel, isSubmitting }: BankAccountCreateFormProps) => {
    const [formData, setFormData] = useState<SupplierBankAccountCreatePayload>({
        account_type: "bank",
        account_name: "",
        account_holder: "",
        account_number: "",
        currency: "KES",
        is_primary: false,
    });

    const handleChange = (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) => {
        const { name, value, type } = e.target;
        const checked = (e.target as HTMLInputElement).checked;
        setFormData((prev) => ({
            ...prev,
            [name]: type === "checkbox" ? checked : value,
        }));
    };

    const handleSubmit = (e: React.FormEvent) => {
        e.preventDefault();
        onSubmit(formData);
    };

    return (
        <form className="sup-form" onSubmit={handleSubmit}>
            <div className="sup-form__row">
                <div className="sup-form__group">
                    <label>Account Type</label>
                    <select name="account_type" value={formData.account_type} onChange={handleChange} className="sup-input">
                        {ACCOUNT_TYPES.map(t => <option key={t.value} value={t.value}>{t.label}</option>)}
                    </select>
                </div>
                <div className="sup-form__group">
                    <label>Account Name *</label>
                    <input name="account_name" type="text" required value={formData.account_name} onChange={handleChange} className="sup-input" placeholder="e.g. Operations Account" />
                </div>
            </div>

            <div className="sup-form__group">
                <label>Account Holder Name *</label>
                <input name="account_holder" type="text" required value={formData.account_holder} onChange={handleChange} className="sup-input" />
            </div>

            <div className="sup-form__row">
                <div className="sup-form__group">
                    <label>Account Number *</label>
                    <input name="account_number" type="text" required value={formData.account_number} onChange={handleChange} className="sup-input" />
                </div>
                <div className="sup-form__group">
                    <label>Currency *</label>
                    <input name="currency" type="text" required maxLength={3} value={formData.currency} onChange={handleChange} className="sup-input" placeholder="e.g. KES" />
                </div>
            </div>

            <div className="sup-form__row">
                <div className="sup-form__group">
                    <label>Bank Name</label>
                    <input name="bank_name" type="text" value={formData.bank_name || ""} onChange={handleChange} className="sup-input" />
                </div>
                <div className="sup-form__group">
                    <label>Bank Branch</label>
                    <input name="branch" type="text" value={formData.branch || ""} onChange={handleChange} className="sup-input" />
                </div>
            </div>

            <div className="sup-form__row">
                <div className="sup-form__group">
                    <label>SWIFT / BIC</label>
                    <input name="swift" type="text" value={formData.swift || ""} onChange={handleChange} className="sup-input" />
                </div>
                <div className="sup-form__group">
                    <label>Routing / Sort Code</label>
                    <input name="routing" type="text" value={formData.routing || ""} onChange={handleChange} className="sup-input" />
                </div>
            </div>

            <div className="sup-form__group">
                <label>IBAN (If applicable)</label>
                <input name="iban" type="text" value={formData.iban || ""} onChange={handleChange} className="sup-input" />
            </div>

            <div className="sup-checkbox sup-mt-2">
                <input type="checkbox" name="is_primary" checked={formData.is_primary || false} onChange={handleChange} />
                <label>Set as primary account for this supplier</label>
            </div>

            <div className="sup-form__actions">
                <button type="button" className="sup-btn sup-btn--secondary" onClick={onCancel} disabled={isSubmitting}>
                    <LuX size={16} /> Cancel
                </button>
                <button type="submit" className="sup-btn sup-btn--primary" disabled={isSubmitting}>
                    <LuSave size={16} /> {isSubmitting ? "Saving..." : "Save Account"}
                </button>
            </div>
        </form>
    );
};

export default BankAccountCreateForm;