import { type FC } from "react";

interface CurrencyAmountProps {
    amount: string | number;
    currency?: string;
}

export const CurrencyAmount: FC<CurrencyAmountProps> = ({ amount, currency = "USD" }) => {
    const numericAmount = Number(amount);

    if (isNaN(numericAmount)) {
        return <span className="inv-text-muted">Invalid amount</span>;
    }

    const formatted = new Intl.NumberFormat("en-US", {
        style: "currency",
        currency,
        minimumFractionDigits: 2,
        maximumFractionDigits: 4,
    }).format(numericAmount);

    return <span className="inv-currency-amount">{formatted}</span>;
};

export default CurrencyAmount;