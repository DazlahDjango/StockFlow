import { useState } from "react";
import { ProcurementConfirmDialog } from "@/components/procurement/common";
import { PROCUREMENT_REASON_MAX_LENGTH } from "@/constants/custom/procurement";

interface PurchaseRequestCancelDialogProps {
    open: boolean;
    loading?: boolean;
    error?: string | null;
    onConfirm: (reason: string) => void;
    onCancel: () => void;
}

export const PurchaseRequestCancelDialog = ({ open, loading, error, onConfirm, onCancel }: PurchaseRequestCancelDialogProps) => {
    const [reason, setReason] = useState("");
    const [localError, setLocalError] = useState<string | null>(null);

    const handleConfirm = () => {
        if (!reason.trim()) {
            setLocalError("A reason is required.");
            return;
        }
        setLocalError(null);
        onConfirm(reason.trim());
    };

    return (
        <ProcurementConfirmDialog
            open={open}
            title="Cancel purchase request"
            description={
                <div className="proc-dialog__reason">
                    <label className="proc-field">
                        <span className="proc-field__label">Reason</span>
                        <textarea
                            className="proc-textarea"
                            rows={3}
                            maxLength={PROCUREMENT_REASON_MAX_LENGTH}
                            value={reason}
                            onChange={(event) => setReason(event.target.value)}
                        />
                    </label>
                    {localError ? <p className="proc-dialog__error">{localError}</p> : null}
                    {error ? <p className="proc-dialog__error">{error}</p> : null}
                </div>
            }
            confirmLabel="Cancel request"
            cancelLabel="Keep request"
            tone="danger"
            loading={loading}
            onConfirm={handleConfirm}
            onCancel={onCancel}
        />
    );
};

export default PurchaseRequestCancelDialog;