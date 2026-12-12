import type { Approval } from "@/types/procurement";
import { orderApprovalSteps } from "@/utils/procurement";
import ApprovalStatusBadge from "./ApprovalStatusBadge";

interface ApprovalStepTimelineProps {
    approvals: Approval[];
}

export const ApprovalStepTimeline = ({ approvals }: ApprovalStepTimelineProps) => {
    const ordered = orderApprovalSteps(approvals);
    if (ordered.length === 0) {
        return null;
    }
    return (
        <ol className="proc-timeline">
            {ordered.map((approval) => (
                <li key={approval.id} className="proc-timeline__item">
                    <div className="proc-timeline__marker">
                        <span className="proc-timeline__step">{approval.step_order}</span>
                    </div>
                    <div className="proc-timeline__content">
                        <div className="proc-timeline__header">
                            <ApprovalStatusBadge status={approval.status} />
                            {approval.decided_at ? <span className="proc-timeline__when">{new Date(approval.decided_at).toLocaleString()}</span> : null}
                        </div>
                        <p className="proc-timeline__meta">
                            {approval.assigned_to ? `Assigned to ${approval.assigned_to}` : "Unassigned"}
                            {approval.due_at ? ` · due ${new Date(approval.due_at).toLocaleString()}` : ""}
                        </p>
                        {approval.note ? <p className="proc-timeline__note">{approval.note}</p> : null}
                    </div>
                </li>
            ))}
        </ol>
    );
};

export default ApprovalStepTimeline;