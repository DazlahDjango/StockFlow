// frontend/src/components/sales/common/SalesFilterBar.tsx

import { X } from "lucide-react";
import type { ReactNode } from "react";

interface FilterChip {
    key: string;
    label: string;
    onRemove: () => void;
}

interface SalesFilterBarProps {
    chips: FilterChip[];
    onClearAll?: () => void;
    children?: ReactNode;
}

export const SalesFilterBar = ({ chips, onClearAll, children }: SalesFilterBarProps) => {
    if (chips.length === 0 && !children) return null;

    return (
        <div className="sls-filter-bar">
            <div className="sls-filter-chips">
                {children}
                {chips.map((chip) => (
                    <span key={chip.key} className="sls-filter-chip">
                        {chip.label}
                        <button type="button" onClick={chip.onRemove} className="sls-filter-chip-remove" aria-label={`Remove ${chip.label} filter`}>
                            <X size={12} />
                        </button>
                    </span>
                ))}
            </div>
            {onClearAll && chips.length > 0 && (
                <button type="button" onClick={onClearAll} className="sls-filter-clear-all">
                    Clear all
                </button>
            )}
        </div>
    );
};

export default SalesFilterBar;