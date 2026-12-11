// frontend/src/components/sales/common/MoneyText.tsx

import { formatMoney } from "@/utils/sales";

interface MoneyTextProps {
    value: string | number | null | undefined;
    currency?: string;
    className?: string;
    variant?: "default" | "positive" | "negative" | "muted";
}

export const MoneyText = ({ value, currency = "KES", className = "", variant = "default" }: MoneyTextProps) => {
    const formatted = formatMoney(value, currency);
    const numValue = parseFloat(String(value ?? 0));

    let variantClass = "sls-money-default";
    if (variant === "positive" || (variant === "default" && numValue > 0)) variantClass = "sls-money-positive";
    if (variant === "negative" || (variant === "default" && numValue < 0)) variantClass = "sls-money-negative";
    if (variant === "muted") variantClass = "sls-money-muted";

    return <span className={`sls-money-text ${variantClass} ${className}`}>{formatted}</span>;
};

export default MoneyText;