// frontend/src/components/suppliers/bankAccounts/BankAccountEditForm.tsx

import { useState } from "react";
import type { SupplierBankAccount, SupplierBankAccountUpdatePayload, SupplierBankAccountType } from "@/types/suppliers";
import { LuSave, LuX } from "react-icons/lu";

interface BankAccountEditFormProps {
    initialData: SupplierBankAccount;
    onSubmit: (payload: SupplierBankAccountUpdatePayload) => void;
    onCancel: () => void;
    isSubmitting?: boolean;
}

const ACCOUNT_TYPES: { value: SupplierBankAccountType; label: string }[] = [
    { value: "bank", label: "Bank Transfer" },
    { value: "mobile_money", label: "Mobile Money" },
    { value: "wallet", label: "Digital Wallet" },
    { value: "other", label: "Other" },
];

const BankAccountEditForm = ({ initialData, onSubmit, onCancel, isSubmitting }: BankAccountEditFormProps) => {
    const [formData, setFormData] = useState<SupplierBankAccountUpdatePayload>({
        account_type: initialData.account_type,
        account_name: initialData.account_name,
        account_holder: initialData.account_holder,
        account_number: initialData.account_number,
        currency: initialData.currency,
        bank_name: initialData.bank_name,
        branch: initialData.branch,
        swift: initialData.swift,
        iban: initialData.iban,
        routing: initialData.routing,
    });

    const handleChange = (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) => {
        const { name, value } = e.target;
        setFormData((prev) => ({ ...prev, [name]: value }));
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
                    <label>Account Name</label>
                    <input name="account_name" type="text" required value={formData.account_name || ""} onChange={handleChange} className="sup-input" />
                </div>
            </div>

            <div className="sup-form__group">
                <label>Account Holder Name</label>
                <input name="account_holder" type="text" required value={formData.account_holder || ""} onChange={handleChange} className="sup-input" />
            </div>

            <div className="sup-form__row">
                <div className="sup-form__group">
                    <label>Account Number</label>
                    <input name="account_number" type="text" required value={formData.account_number || ""} onChange={handleChange} className="sup-input" />
                </div>
                <div className="sup-form__group">
                    <label>Currency</label>
                    <input name="currency" type="text" required maxLength={3} value={formData.currency || ""} onChange={handleChange} className="sup-input" />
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

            <div className="sup-form__actions">
                <button type="button" className="sup-btn sup-btn--secondary" onClick={onCancel} disabled={isSubmitting}>
                    <LuX size={16} /> Cancel
                </button>
                <button type="submit" className="sup-btn sup-btn--primary" disabled={isSubmitting}>
                    <LuSave size={16} /> {isSubmitting ? "Saving..." : "Save Changes"}
                </button>
            </div>
        </form>
    );
};

export default BankAccountEditForm;