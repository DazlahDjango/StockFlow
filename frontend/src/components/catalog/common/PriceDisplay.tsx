// frontend/src/components/catalog/common/PriceDisplay.tsx

import { formatPrice } from "@/utils/catalog";

export interface PriceDisplayProps {
    amount: string | null | undefined;
    currency?: string | null;
    className?: string;
    fallback?: string;
}

export const PriceDisplay = ({
    amount,
    currency = "KES",
    className = "",
    fallback = "—"
}: PriceDisplayProps) => {
    const formatted = formatPrice(amount, currency, 2, fallback);

    if (formatted === fallback) {
        return <span className={`cat-text-muted ${className}`.trim()}>{fallback}</span>;
    }

    return (
        <span className={`cat-price-display ${className}`.trim()}>
            {formatted}
        </span>
    );
};

export default PriceDisplay;