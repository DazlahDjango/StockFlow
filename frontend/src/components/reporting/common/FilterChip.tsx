// frontend/src/components/reporting/common/FilterChip.tsx

import { LuX } from "react-icons/lu";

export interface FilterChipProps {
    label: string;
    onRemove?: () => void;
    tone?: "neutral" | "violet" | "info";
    className?: string;
}

const FilterChip = ({ label, onRemove, tone = "neutral", className = "" }: FilterChipProps) => (
    <span className={`rpt-filter-chip rpt-filter-chip--${tone} ${className}`.trim()}>
        <span className="rpt-filter-chip__label">{label}</span>
        {onRemove && (
            <button type="button" className="rpt-filter-chip__remove" onClick={onRemove} aria-label={`Remove ${label}`}>
                <LuX size={12} />
            </button>
        )}
    </span>
);

export default FilterChip;