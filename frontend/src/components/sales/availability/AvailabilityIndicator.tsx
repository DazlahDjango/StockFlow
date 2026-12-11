// frontend/src/components/sales/availability/AvailabilityIndicator.tsx

import { Check, X } from "lucide-react";

interface AvailabilityIndicatorProps {
    available: boolean;
    shortfall?: string;
}

export const AvailabilityIndicator = ({ available, shortfall }: AvailabilityIndicatorProps) => {
    if (available) return <div className="sls-flex sls-items-center sls-gap-1 sls-text-success"><Check size={14} /> <span>In Stock</span></div>;
    return <div className="sls-flex sls-items-center sls-gap-1 sls-text-danger"><X size={14} /> <span>Short: {shortfall}</span></div>;
};

export default AvailabilityIndicator;