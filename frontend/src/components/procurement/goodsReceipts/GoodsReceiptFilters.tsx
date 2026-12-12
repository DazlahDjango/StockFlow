import { useEffect, useState } from "react";
import type { GoodsReceiptFilters as GoodsReceiptFiltersType, GoodsReceiptStatus } from "@/types/procurement";
import { GOODS_RECEIPT_STATUS_LABELS } from "@/constants/custom/procurement";

interface GoodsReceiptFiltersProps {
    value: GoodsReceiptFiltersType;
    onChange: (next: GoodsReceiptFiltersType) => void;
    onReset?: () => void;
}

const STATUS_OPTIONS = Object.entries(GOODS_RECEIPT_STATUS_LABELS) as Array<[GoodsReceiptStatus, string]>;

export const GoodsReceiptFilters = ({ value, onChange, onReset }: GoodsReceiptFiltersProps) => {
    const [search, setSearch] = useState(value.search ?? "");
    const [statuses, setStatuses] = useState<GoodsReceiptStatus[]>(Array.isArray(value.status) ? value.status : value.status ? [value.status] : []);

    useEffect(() => {
        setSearch(value.search ?? "");
        setStatuses(Array.isArray(value.status) ? value.status : value.status ? [value.status] : []);
    }, [value.search, value.status]);

    const toggleStatus = (status: GoodsReceiptStatus) => {
        const next = statuses.includes(status) ? statuses.filter((s) => s !== status) : [...statuses, status];
        setStatuses(next);
        onChange({ ...value, status: next.length ? next : undefined });
    };

    return (
        <div className="proc-filters">
            <div className="proc-filters__row">
                <input type="search" className="proc-input proc-input--search" value={search} onChange={(event) => { setSearch(event.target.value); onChange({ ...value, search: event.target.value || undefined }); }} placeholder="Search by reference, tracking or notes" />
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

export default GoodsReceiptFilters;