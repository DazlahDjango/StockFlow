import { useEffect, useState } from "react";
import type { ApprovalFilters as ApprovalFiltersType, ApprovalStatus, ApprovalTargetType } from "@/types/procurement";
import { APPROVAL_STATUS_LABELS, APPROVAL_TARGET_TYPE_LABELS } from "@/constants/custom/procurement";

interface ApprovalFiltersProps {
    value: ApprovalFiltersType;
    onChange: (next: ApprovalFiltersType) => void;
    onReset?: () => void;
}

const STATUS_OPTIONS = Object.entries(APPROVAL_STATUS_LABELS) as Array<[ApprovalStatus, string]>;
const TARGET_OPTIONS = Object.entries(APPROVAL_TARGET_TYPE_LABELS) as Array<[ApprovalTargetType, string]>;

export const ApprovalFilters = ({ value, onChange, onReset }: ApprovalFiltersProps) => {
    const [statuses, setStatuses] = useState<ApprovalStatus[]>(Array.isArray(value.status) ? value.status : value.status ? [value.status] : []);
    const [targetType, setTargetType] = useState<ApprovalTargetType | "">(value.target_type ?? "");

    useEffect(() => {
        setStatuses(Array.isArray(value.status) ? value.status : value.status ? [value.status] : []);
        setTargetType(value.target_type ?? "");
    }, [value.status, value.target_type]);

    const toggleStatus = (status: ApprovalStatus) => {
        const next = statuses.includes(status) ? statuses.filter((s) => s !== status) : [...statuses, status];
        setStatuses(next);
        onChange({ ...value, status: next.length ? next : undefined });
    };

    return (
        <div className="proc-filters">
            <div className="proc-filters__row">
                <select className="proc-select" value={targetType} onChange={(event) => { const next = (event.target.value as ApprovalTargetType) || ""; setTargetType(next); onChange({ ...value, target_type: next || undefined }); }}>
                    <option value="">All targets</option>
                    {TARGET_OPTIONS.map(([target, label]) => <option key={target} value={target}>{label}</option>)}
                </select>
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
        </div>
    );
};

export default ApprovalFilters;