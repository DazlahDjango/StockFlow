import { ChevronRight } from "lucide-react";
import type { ApprovalListItem } from "@/types/procurement";
import { APPROVAL_TARGET_TYPE_LABELS } from "@/constants/custom/procurement";
import { hoursUntilDue, isApprovalOverdue } from "@/utils/procurement";
import ApprovalStatusBadge from "./ApprovalStatusBadge";

interface ApprovalTableProps {
    items: ApprovalListItem[];
    onSelect?: (id: string) => void;
    className?: string;
}

export const ApprovalTable = ({ items, onSelect, className }: ApprovalTableProps) => {
    return (
        <div className={`proc-table-wrap ${className ?? ""}`.trim()}>
            <table className="proc-table">
                <thead>
                    <tr>
                        <th className="proc-table__th">Target</th>
                        <th className="proc-table__th">Target ID</th>
                        <th className="proc-table__th proc-table__th--right">Step</th>
                        <th className="proc-table__th">Status</th>
                        <th className="proc-table__th">Assigned to</th>
                        <th className="proc-table__th">Due</th>
                        <th className="proc-table__th" />
                    </tr>
                </thead>
                <tbody>
                    {items.map((item) => {
                        const overdue = isApprovalOverdue(item);
                        const hours = hoursUntilDue(item);
                        return (
                            <tr key={item.id} className={`proc-table__row ${overdue ? "proc-table__row--overdue" : ""}`.trim()} onClick={() => onSelect?.(item.id)}>
                                <td className="proc-table__td">{APPROVAL_TARGET_TYPE_LABELS[item.target_type]}</td>
                                <td className="proc-table__td"><code className="proc-reference-cell__code">{item.target_id}</code></td>
                                <td className="proc-table__td proc-table__td--right">{item.step_order}</td>
                                <td className="proc-table__td"><ApprovalStatusBadge status={item.status} /></td>
                                <td className="proc-table__td">{item.assigned_to ?? "—"}</td>
                                <td className="proc-table__td">
                                    {item.due_at ? (
                                        <span className={overdue ? "proc-text--danger" : hours !== null && hours <= 24 ? "proc-text--warning" : ""}>
                                            {new Date(item.due_at).toLocaleString()}
                                        </span>
                                    ) : "—"}
                                </td>
                                <td className="proc-table__td proc-table__td--right"><ChevronRight size={16} /></td>
                            </tr>
                        );
                    })}
                </tbody>
            </table>
        </div>
    );
};

export default ApprovalTable;