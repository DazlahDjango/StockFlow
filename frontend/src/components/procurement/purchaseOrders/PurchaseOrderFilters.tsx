import { useEffect, useState } from "react";
import type { ProcurementPriority, PurchaseOrderFilters as PurchaseOrderFiltersType, PurchaseOrderStatus } from "@/types/procurement";
import { PROCUREMENT_PRIORITY_LABELS, PURCHASE_ORDER_STATUS_LABELS } from "@/constants/custom/procurement";

interface PurchaseOrderFiltersProps {
    value: PurchaseOrderFiltersType;
    onChange: (next: PurchaseOrderFiltersType) => void;
    onReset?: () => void;
}

const STATUS_OPTIONS = Object.entries(PURCHASE_ORDER_STATUS_LABELS) as Array<[PurchaseOrderStatus, string]>;
const PRIORITY_OPTIONS = Object.entries(PROCUREMENT_PRIORITY_LABELS) as Array<[ProcurementPriority, string]>;

export const PurchaseOrderFilters = ({ value, onChange, onReset }: PurchaseOrderFiltersProps) => {
    const [search, setSearch] = useState(value.search ?? "");
    const [statuses, setStatuses] = useState<PurchaseOrderStatus[]>(Array.isArray(value.status) ? value.status : value.status ? [value.status] : []);
    const [priorities, setPriorities] = useState<ProcurementPriority[]>(Array.isArray(value.priority) ? value.priority : value.priority ? [value.priority] : []);

    useEffect(() => {
        setSearch(value.search ?? "");
        setStatuses(Array.isArray(value.status) ? value.status : value.status ? [value.status] : []);
        setPriorities(Array.isArray(value.priority) ? value.priority : value.priority ? [value.priority] : []);
    }, [value.search, value.status, value.priority]);

    const toggleStatus = (status: PurchaseOrderStatus) => {
        const next = statuses.includes(status) ? statuses.filter((s) => s !== status) : [...statuses, status];
        setStatuses(next);
        onChange({ ...value, status: next.length ? next : undefined });
    };

    const togglePriority = (priority: ProcurementPriority) => {
        const next = priorities.includes(priority) ? priorities.filter((p) => p !== priority) : [...priorities, priority];
        setPriorities(next);
        onChange({ ...value, priority: next.length ? next : undefined });
    };

    return (
        <div className="proc-filters">
            <div className="proc-filters__row">
                <input type="search" className="proc-input proc-input--search" value={search} onChange={(event) => { setSearch(event.target.value); onChange({ ...value, search: event.target.value || undefined }); }} placeholder="Search by reference, tracking or notes" />
                <label className="proc-filters__checkbox">
                    <input type="checkbox" checked={Boolean(value.overdue)} onChange={(event) => onChange({ ...value, overdue: event.target.checked || undefined })} />
                    Overdue only
                </label>
                <button type="button" className="proc-btn proc-btn--ghost" onClick={onReset}>Reset</button>
            </div>
            <div className="proc-filters__chips">
                {STATUS_OPTIONS.map(([status, label]) => (
                    <button key={status} type="button" className={`proc-chip ${statuses.includes(status) ? "proc-chip--active" : ""}`.trim()} onClick={() => toggleStatus(status)}>{label}</button>
                ))}
            </div>
            <div className="proc-filters__chips">
                {PRIORITY_OPTIONS.map(([priority, label]) => (
                    <button key={priority} type="button" className={`proc-chip proc-chip--priority ${priorities.includes(priority) ? "proc-chip--active" : ""}`.trim()} onClick={() => togglePriority(priority)}>{label}</button>
                ))}
            </div>
        </div>
    );
};

export default PurchaseOrderFilters;