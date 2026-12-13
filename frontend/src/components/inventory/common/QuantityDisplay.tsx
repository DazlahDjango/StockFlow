import { type FC } from "react";

interface QuantityDisplayProps {
    quantity: string | number;
    direction?: "in" | "out" | "neutral";
    precision?: number;
}

export const QuantityDisplay: FC<QuantityDisplayProps> = ({ quantity, direction, precision = 4 }) => {
    const value = Number(quantity);

    if (isNaN(value)) {
        return <span className="inv-text-muted">-</span>;
    }

    const formatted = value.toFixed(precision);
    let colorClass = "inv-text-primary";

    if (direction === "in") colorClass = "inv-text-success";
    if (direction === "out") colorClass = "inv-text-danger";

    const prefix = direction === "in" ? "+" : direction === "out" ? "-" : "";

    return (
        <span className={`inv-quantity-display ${colorClass}`}>
            {prefix}{formatted}
        </span>
    );
};

export default QuantityDisplay;