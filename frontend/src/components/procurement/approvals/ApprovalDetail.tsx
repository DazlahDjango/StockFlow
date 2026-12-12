import { useCallback, useEffect, useMemo, useState } from "react";
import { useNavigate } from "react-router-dom";
import { CheckCircle2, XCircle, ArrowUpCircle, Undo2 } from "lucide-react";
import type { ApprovalDecision } from "@/types/procurement";
import { useApprovalDetail, useProcurementScope } from "@/hooks/procurement";
import { useProcurementContext } from "@/contexts/procurement";
import { ProcurementEmptyState } from "@/components/procurement/common";
import { APPROVAL_TARGET_TYPE_LABELS } from "@/constants/custom/procurement";
import { canDecideApproval, isApprovalOverdue } from "@/utils/procurement";
import ApprovalStatusBadge from "./ApprovalStatusBadge";
import ApprovalDecisionDialog from "./ApprovalDecisionDialog";

interface ApprovalDetailProps {
    approvalId: string;
}

export const ApprovalDetail = ({ approvalId }: ApprovalDetailProps) => {
    const navigate = useNavigate();
    const { tenantSlug } = useProcurementContext();
    const { isReady } = useProcurementScope(tenantSlug);
    const { item, loading, error, fetchDetail, decide, mutationLoading, mutationError, reset } = useApprovalDetail();
    const [dialogOpen, setDialogOpen] = useState(false);
    const [selectedDecision, setSelectedDecision] = useState<ApprovalDecision | null>(null);

    useEffect(() => {
        if (!tenantSlug || !approvalId) {
            return;
        }
        fetchDetail(tenantSlug, approvalId).catch(() => undefined);
        return () => {
            reset();
        };
    }, [tenantSlug, approvalId, fetchDetail, reset]);

    const canDecide = useMemo(() => (item ? canDecideApproval(item) : false), [item]);

    const openDecision = useCallback((decision: ApprovalDecision) => {
        setSelectedDecision(decision);
        setDialogOpen(true);
    }, []);

    const closeDecision = useCallback(() => {
        setDialogOpen(false);
        setSelectedDecision(null);
    }, []);

    const handleDecision = useCallback(async (decision: ApprovalDecision, note: string) => {
        if (!tenantSlug || !approvalId) {
            return;
        }
        try {
            await decide(tenantSlug, approvalId, { decision, note });
            closeDecision();
        } catch {
            // surfaced via mutationError
        }
    }, [tenantSlug, approvalId, decide, closeDecision]);

    if (!isReady) {
        return null;
    }
    if (loading && !item) {
        return <div className="proc-detail__loading">Loading approval...</div>;
    }
    if (error) {
        return <div className="proc-detail__error">{error.message}</div>;
    }
    if (!item) {
        return (
            <ProcurementEmptyState
                title="Approval not found"
                description="The approval record could not be loaded."
                action={<button type="button" className="proc-btn proc-btn--primary" onClick={() => navigate(`/t/${tenantSlug}/procurement/approvals`)}>Back to list</button>}
            />
        );
    }

    return (
        <section className="proc-detail">
            <header className="proc-detail__header">
                <div className="proc-detail__title-wrap">
                    <span className="proc-detail__eyebrow">{APPROVAL_TARGET_TYPE_LABELS[item.target_type]}</span>
                    <ApprovalStatusBadge status={item.status} />
                    <h2 className="proc-detail__title">Target {item.target_id}</h2>
                </div>
                <div className="proc-detail__actions">
                    {canDecide ? (
                        <>
                            <button type="button" className="proc-btn proc-btn--success" onClick={() => openDecision("approve")}><CheckCircle2 size={14} /> Approve</button>
                            <button type="button" className="proc-btn proc-btn--danger" onClick={() => openDecision("reject")}><XCircle size={14} /> Reject</button>
                            <button type="button" className="proc-btn proc-btn--warning" onClick={() => openDecision("escalate")}><ArrowUpCircle size={14} /> Escalate</button>
                            <button type="button" className="proc-btn proc-btn--ghost" onClick={() => openDecision("withdraw")}><Undo2 size={14} /> Withdraw</button>
                        </>
                    ) : null}
                </div>
            </header>
            <dl className="proc-detail__meta">
                <div className="proc-detail__meta-item"><dt>Step</dt><dd>{item.step_order}</dd></div>
                <div className="proc-detail__meta-item"><dt>Assigned to</dt><dd>{item.assigned_to ?? "—"}</dd></div>
                <div className="proc-detail__meta-item"><dt>Required role</dt><dd>{item.required_role || "—"}</dd></div>
                <div className="proc-detail__meta-item"><dt>Due at</dt><dd>{item.due_at ? new Date(item.due_at).toLocaleString() : "—"}</dd></div>
                <div className="proc-detail__meta-item"><dt>Decided by</dt><dd>{item.decided_by ?? "—"}</dd></div>
                <div className="proc-detail__meta-item"><dt>Decided at</dt><dd>{item.decided_at ? new Date(item.decided_at).toLocaleString() : "—"}</dd></div>
                <div className="proc-detail__meta-item"><dt>Overdue</dt><dd>{isApprovalOverdue(item) ? "Yes" : "No"}</dd></div>
            </dl>
            {item.note ? <p className="proc-detail__notes">{item.note}</p> : null}
            <ApprovalDecisionDialog
                open={dialogOpen}
                decision={selectedDecision}
                loading={mutationLoading}
                error={mutationError?.message ?? null}
                onConfirm={handleDecision}
                onCancel={closeDecision}
            />
        </section>
    );
};

export default ApprovalDetail;