export const isAvailable = (available: string, requested: string): boolean => {
    return parseFloat(available) >= parseFloat(requested);
};

export const formatIncoming = (incoming: string): string => {
    const value = parseFloat(incoming);
    return value > 0 ? `+${value}` : "0";
};