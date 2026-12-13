export const calculateAvailable = (onHand: string, reserved: string): string => {
    const on = parseFloat(onHand);
    const res = parseFloat(reserved);
    const available = on - res;
    return available > 0 ? available.toFixed(4) : "0.0000";
};

export const hasStock = (onHand: string): boolean => parseFloat(onHand) > 0;

export const isLowStock = (onHand: string, threshold: number): boolean => parseFloat(onHand) <= threshold;