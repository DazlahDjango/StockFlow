import type { MovementDirection, MovementType } from "../../types/inventory";

export const isInbound = (direction: MovementDirection): boolean => direction === "in";
export const isOutbound = (direction: MovementDirection): boolean => direction === "out";
export const isNeutral = (direction: MovementDirection): boolean => direction === "neutral";

export const formatMovementQuantity = (quantity: string, direction: MovementDirection): string => {
    const value = parseFloat(quantity);
    if (direction === "in") return `+${value}`;
    if (direction === "out") return `-${value}`;
    return `${value}`;
};

export const getMovementTypeLabel = (type: MovementType): string => {
    switch (type) {
        case "receipt": return "Receipt";
        case "issue": return "Issue";
        case "transfer_out": return "Transfer Out";
        case "transfer_in": return "Transfer In";
        case "adjustment_in": return "Adjustment In";
        case "adjustment_out": return "Adjustment Out";
        case "count_variance": return "Count Variance";
        case "return_in": return "Return In";
        case "return_out": return "Return Out";
        case "reversal": return "Reversal";
        default: return type;
    }
};