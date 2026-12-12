// frontend/src/components/suppliers/bankAccounts/BankAccountMaskedField.tsx

import { maskAccountNumber, maskIban, maskSwift, maskRouting } from "@/utils/suppliers";

interface BankAccountMaskedFieldProps {
    field: "account_number" | "iban" | "swift" | "routing";
    value: string;
}

const BankAccountMaskedField = ({ field, value }: BankAccountMaskedFieldProps) => {
    if (!value) return <span className="sup-text-muted">—</span>;

    let masked = "";
    if (field === "iban") masked = maskIban(value);
    else if (field === "swift") masked = maskSwift(value);
    else if (field === "routing") masked = maskRouting(value);
    else masked = maskAccountNumber(value);

    return <span className="sup-bank-masked">{masked}</span>;
};

export default BankAccountMaskedField;