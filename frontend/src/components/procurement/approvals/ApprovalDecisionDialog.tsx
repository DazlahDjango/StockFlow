import { useState } from "react";
import type { ApprovalDecision } from "@/types/procurement";
import { ProcurementConfirmDialog } from "@/components/procurement/common";
import { APPROVAL_DECISION_LABELS, PROCUREMENT_APPROVAL_NOTE_MAX_LENGTH } from "@/constants/custom/procurement";

interface ApprovalDecisionDialogProps {
    open: boolean;
    decision: ApprovalDecision | null;
    loading?: boolean;
    error?: string | null;
    onConfirm: (decision: ApprovalDecision, note: string) => void;
    onCancel: () => void;
}

const TONE_BY_DECISION: Record<ApprovalDecision, "primary" | "danger" | "warning"> = {
    approve: "primary",
    reject: "danger",
    escalate: "warning",
    withdraw: "warning",
};

export const ApprovalDecisionDialog = ({ open, decision, loading, error, onConfirm, onCancel }: ApprovalDecisionDialogProps) => {
    const [note, setNote] = useState("");
    const [localError, setLocalError] = useState<string | null>(null);

    const handleConfirm = () => {
        if (!decision) {
            setLocalError("Select a decision first.");
            return;
        }
        if ((decision === "reject" || decision === "escalate") && !note.trim()) {
            setLocalError("A note is required for this decision.");
            return;
        }
        setLocalError(null);
        onConfirm(decision, note.trim());
    };

    const label = decision ? APPROVAL_DECISION_LABELS[decision] : "Decide";
    const tone = decision ? TONE_BY_DECISION[decision] : "primary";

    return (
        <ProcurementConfirmDialog
            open={open}
            title={`${label} approval`}
            description={
                <div className="proc-dialog__reason">
                    <label className="proc-field">
                        <span className="proc-field__label">Note</span>
                        <textarea className="proc-textarea" rows={3} maxLength={PROCUREMENT_APPROVAL_NOTE_MAX_LENGTH} value={note} onChange={(event) => setNote(event.target.value)} />
                    </label>
                    {localError ? <p className="proc-dialog__error">{localError}</p> : null}
                    {error ? <p className="proc-dialog__error">{error}</p> : null}
                </div>
            }
            confirmLabel={label}
            cancelLabel="Cancel"
            tone={tone}
            loading={loading}
            onConfirm={handleConfirm}
            onCancel={onCancel}
        />
    );
};

export default ApprovalDecisionDialog;