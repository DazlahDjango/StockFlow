// frontend/src/components/catalog/images/PrimaryImageBadge.tsx

import { Star } from "lucide-react";

export interface PrimaryImageBadgeProps {
    isPrimary: boolean;
    className?: string;
}

export const PrimaryImageBadge = ({ isPrimary, className = "" }: PrimaryImageBadgeProps) => {
    if (!isPrimary) return null;

    return (
        <span className={`cat-primary-badge ${className}`.trim()} title="Primary Image">
            <Star size={12} className="cat-fill-current" />
            Primary
        </span>
    );
};

export default PrimaryImageBadge;