import type { ApprovalListItem } from "@/types/procurement";
import { APPROVAL_TARGET_TYPE_LABELS } from "@/constants/custom/procurement";
import { isApprovalOverdue } from "@/utils/procurement";
import ApprovalStatusBadge from "./ApprovalStatusBadge";

interface ApprovalCardProps {
    item: ApprovalListItem;
    onSelect?: (id: string) => void;
}

export const ApprovalCard = ({ item, onSelect }: ApprovalCardProps) => {
    const overdue = isApprovalOverdue(item);
    return (
        <article className={`proc-card ${overdue ? "proc-card--overdue" : ""}`.trim()} onClick={() => onSelect?.(item.id)}>
            <header className="proc-card__header">
                <span className="proc-card__eyebrow">{APPROVAL_TARGET_TYPE_LABELS[item.target_type]}</span>
                <ApprovalStatusBadge status={item.status} />
            </header>
            <h3 className="proc-card__title">Target {item.target_id}</h3>
            <dl className="proc-card__meta">
                <div className="proc-card__meta-row"><dt>Step</dt><dd>{item.step_order}</dd></div>
                <div className="proc-card__meta-row"><dt>Assigned to</dt><dd>{item.assigned_to ?? "—"}</dd></div>
                <div className="proc-card__meta-row"><dt>Due</dt><dd>{item.due_at ? new Date(item.due_at).toLocaleString() : "—"}</dd></div>
            </dl>
        </article>
    );
};

export default ApprovalCard;