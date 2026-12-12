import { useEffect, useState } from "react";
import type { PurchaseRequestFilters as PurchaseRequestFiltersType, PurchaseRequestStatus } from "@/types/procurement";
import { PURCHASE_REQUEST_STATUS_LABELS } from "@/constants/custom/procurement";

interface PurchaseRequestFiltersProps {
    value: PurchaseRequestFiltersType;
    onChange: (next: PurchaseRequestFiltersType) => void;
    onReset?: () => void;
}

const STATUS_OPTIONS = Object.entries(PURCHASE_REQUEST_STATUS_LABELS) as Array<[PurchaseRequestStatus, string]>;

export const PurchaseRequestFilters = ({ value, onChange, onReset }: PurchaseRequestFiltersProps) => {
    const [search, setSearch] = useState(value.search ?? "");
    const [statuses, setStatuses] = useState<PurchaseRequestStatus[]>(
        Array.isArray(value.status) ? value.status : value.status ? [value.status] : []
    );

    useEffect(() => {
        setSearch(value.search ?? "");
        setStatuses(Array.isArray(value.status) ? value.status : value.status ? [value.status] : []);
    }, [value.search, value.status]);

    const toggleStatus = (status: PurchaseRequestStatus) => {
        const next = statuses.includes(status) ? statuses.filter((s) => s !== status) : [...statuses, status];
        setStatuses(next);
        onChange({ ...value, status: next.length ? next : undefined });
    };

    const handleSearchChange = (event: React.ChangeEvent<HTMLInputElement>) => {
        setSearch(event.target.value);
        onChange({ ...value, search: event.target.value || undefined });
    };

    return (
        <div className="proc-filters">
            <div className="proc-filters__row">
                <input type="search" className="proc-input proc-input--search" value={search} onChange={handleSearchChange} placeholder="Search by reference, title or notes" />
                <button type="button" className="proc-btn proc-btn--ghost" onClick={onReset}>Reset</button>
            </div>
            <div className="proc-filters__chips">
                {STATUS_OPTIONS.map(([status, label]) => (
                    <button
                        key={status}
                        type="button"
                        className={`proc-chip ${statuses.includes(status) ? "proc-chip--active" : ""}`.trim()}
                        onClick={() => toggleStatus(status)}
                    >
                        {label}
                    </button>
                ))}
            </div>
        </div>
    );
};

export default PurchaseRequestFilters;