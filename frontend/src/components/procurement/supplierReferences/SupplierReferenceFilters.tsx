import { useEffect, useState } from "react";
import type { SupplierOrderReferenceFilters as SupplierOrderReferenceFiltersType, SupplierOrderReferenceStatus } from "@/types/procurement";
import { SUPPLIER_REFERENCE_STATUS_LABELS } from "@/constants/custom/procurement";

interface SupplierReferenceFiltersProps {
    value: SupplierOrderReferenceFiltersType;
    onChange: (next: SupplierOrderReferenceFiltersType) => void;
    onReset?: () => void;
}

const STATUS_OPTIONS = Object.entries(SUPPLIER_REFERENCE_STATUS_LABELS) as Array<[SupplierOrderReferenceStatus, string]>;

export const SupplierReferenceFilters = ({ value, onChange, onReset }: SupplierReferenceFiltersProps) => {
    const [search, setSearch] = useState(value.search ?? "");
    const [statuses, setStatuses] = useState<SupplierOrderReferenceStatus[]>(Array.isArray(value.status) ? value.status : value.status ? [value.status] : []);

    useEffect(() => {
        setSearch(value.search ?? "");
        setStatuses(Array.isArray(value.status) ? value.status : value.status ? [value.status] : []);
    }, [value.search, value.status]);

    const toggleStatus = (status: SupplierOrderReferenceStatus) => {
        const next = statuses.includes(status) ? statuses.filter((s) => s !== status) : [...statuses, status];
        setStatuses(next);
        onChange({ ...value, status: next.length ? next : undefined });
    };

    return (
        <div className="proc-filters">
            <div className="proc-filters__row">
                <input type="search" className="proc-input proc-input--search" value={search} onChange={(event) => { setSearch(event.target.value); onChange({ ...value, search: event.target.value || undefined }); }} placeholder="Search by reference or notes" />
                <button type="button" className="proc-btn proc-btn--ghost" onClick={onReset}>Reset</button>
            </div>
            <div className="proc-filters__chips">
                {STATUS_OPTIONS.map(([status, label]) => (
                    <button key={status} type="button" className={`proc-chip ${statuses.includes(status) ? "proc-chip--active" : ""}`.trim()} onClick={() => toggleStatus(status)}>{label}</button>
                ))}
            </div>
        </div>
    );
};

export default SupplierReferenceFilters;