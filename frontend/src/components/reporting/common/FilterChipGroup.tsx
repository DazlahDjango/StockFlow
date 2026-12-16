// frontend/src/components/reporting/common/FilterChipGroup.tsx

import type { ReactNode } from "react";

export interface FilterChipGroupProps {
    label?: string;
    children?: ReactNode;
    onClear?: () => void;
    count?: number;
    className?: string;
}

const FilterChipGroup = ({ label, children, onClear, count, className = "" }: FilterChipGroupProps) => (
    <div className={`rpt-filter-chip-group ${className}`.trim()}>
        {label && (
            <span className="rpt-filter-chip-group__label">
                {label}
                {typeof count === "number" && count > 0 && <span className="rpt-filter-chip-group__count">{count}</span>}
            </span>
        )}
        <div className="rpt-filter-chip-group__chips">{children}</div>
        {onClear && (count ?? 0) > 0 && (
            <button type="button" className="rpt-btn rpt-btn--ghost rpt-btn--sm" onClick={onClear}>
                Clear all
            </button>
        )}
    </div>
);

export default FilterChipGroup;