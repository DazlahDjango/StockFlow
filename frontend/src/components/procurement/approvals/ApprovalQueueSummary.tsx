import { AlertTriangle, CheckCircle2, Clock } from "lucide-react";

interface ApprovalQueueSummaryProps {
    pending: number;
    overdue: number;
    decided: number;
}

export const ApprovalQueueSummary = ({ pending, overdue, decided }: ApprovalQueueSummaryProps) => {
    return (
        <section className="proc-approval-summary">
            <div className="proc-approval-summary__item proc-approval-summary__item--pending">
                <Clock size={18} />
                <div className="proc-approval-summary__content">
                    <span className="proc-approval-summary__value">{pending}</span>
                    <span className="proc-approval-summary__label">Pending</span>
                </div>
            </div>
            <div className="proc-approval-summary__item proc-approval-summary__item--overdue">
                <AlertTriangle size={18} />
                <div className="proc-approval-summary__content">
                    <span className="proc-approval-summary__value">{overdue}</span>
                    <span className="proc-approval-summary__label">Overdue</span>
                </div>
            </div>
            <div className="proc-approval-summary__item proc-approval-summary__item--decided">
                <CheckCircle2 size={18} />
                <div className="proc-approval-summary__content">
                    <span className="proc-approval-summary__value">{decided}</span>
                    <span className="proc-approval-summary__label">Decided</span>
                </div>
            </div>
        </section>
    );
};

export default ApprovalQueueSummary;