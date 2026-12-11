// frontend/src/components/sales/common/QuantityText.tsx

import { formatQuantity } from "@/utils/sales";

interface QuantityTextProps {
    value: string | number | null | undefined;
    uom?: string;
    className?: string;
    precision?: number;
    variant?: "default" | "positive" | "negative" | "muted";
}

export const QuantityText = ({ value, uom, className = "", precision = 3, variant = "default" }: QuantityTextProps) => {
    const formatted = formatQuantity(value, { precision, uom });
    const numValue = parseFloat(String(value ?? 0));

    let variantClass = "sls-qty-default";
    if (variant === "positive" || (variant === "default" && numValue > 0)) variantClass = "sls-qty-positive";
    if (variant === "negative" || (variant === "default" && numValue < 0)) variantClass = "sls-qty-negative";
    if (variant === "muted") variantClass = "sls-qty-muted";

    return <span className={`sls-qty-text ${variantClass} ${className}`}>{formatted}</span>;
};

export default QuantityText;