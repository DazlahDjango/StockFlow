import { formatDecimal } from "@/utils/procurement";

interface CurrencyAmountProps {
    amount: string | number | null | undefined;
    currency?: string;
    className?: string;
    showCurrency?: boolean;
    decimals?: number;
}

const resolveLocale = (currency: string | undefined): string => {
    if (!currency) {
        return "en-US";
    }
    return "en-US";
};

export const CurrencyAmount = ({ amount, currency, className, showCurrency = true, decimals = 2 }: CurrencyAmountProps) => {
    const numeric = Number(amount ?? 0);
    const safe = Number.isFinite(numeric) ? numeric : 0;
    const formatted = safe.toLocaleString(resolveLocale(currency), {
        minimumFractionDigits: decimals,
        maximumFractionDigits: decimals,
    });
    const label = showCurrency && currency ? `${formatted} ${currency}` : formatted;
    return (
        <span className={`proc-amount ${className ?? ""}`.trim()} title={formatDecimal(safe, 4)}>
            {label}
        </span>
    );
};

export default CurrencyAmount;