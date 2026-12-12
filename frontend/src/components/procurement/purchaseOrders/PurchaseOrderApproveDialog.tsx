import { useState } from "react";
import { ProcurementConfirmDialog } from "@/components/procurement/common";
import { PROCUREMENT_APPROVAL_NOTE_MAX_LENGTH } from "@/constants/custom/procurement";

interface PurchaseOrderApproveDialogProps {
    open: boolean;
    loading?: boolean;
    error?: string | null;
    onConfirm: (note: string) => void;
    onCancel: () => void;
}

export const PurchaseOrderApproveDialog = ({ open, loading, error, onConfirm, onCancel }: PurchaseOrderApproveDialogProps) => {
    const [note, setNote] = useState("");

    return (
        <ProcurementConfirmDialog
            open={open}
            title="Approve purchase order"
            description={
                <div className="proc-dialog__reason">
                    <label className="proc-field">
                        <span className="proc-field__label">Note (optional)</span>
                        <textarea className="proc-textarea" rows={3} maxLength={PROCUREMENT_APPROVAL_NOTE_MAX_LENGTH} value={note} onChange={(event) => setNote(event.target.value)} />
                    </label>
                    {error ? <p className="proc-dialog__error">{error}</p> : null}
                </div>
            }
            confirmLabel="Approve"
            cancelLabel="Cancel"
            tone="primary"
            loading={loading}
            onConfirm={() => onConfirm(note.trim())}
            onCancel={onCancel}
        />
    );
};

export default PurchaseOrderApproveDialog;