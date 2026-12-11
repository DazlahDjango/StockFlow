// frontend/src/components/sales/common/SalesLoadingIndicator.tsx

import { Loader2 } from "lucide-react";

interface SalesLoadingIndicatorProps {
    size?: "sm" | "md" | "lg";
    className?: string;
    label?: string;
}

export const SalesLoadingIndicator = ({ size = "md", className = "", label }: SalesLoadingIndicatorProps) => {
    const sizeMap = { sm: 14, md: 18, lg: 24 };
    return (
        <span className={`sls-loading-indicator ${className}`}>
            <Loader2 size={sizeMap[size]} className="sls-spin" />
            {label && <span className="sls-loading-label">{label}</span>}
        </span>
    );
};

export default SalesLoadingIndicator;