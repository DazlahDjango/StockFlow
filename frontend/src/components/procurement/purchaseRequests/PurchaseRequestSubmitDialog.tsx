import { ProcurementConfirmDialog } from "@/components/procurement/common";

interface PurchaseRequestSubmitDialogProps {
    open: boolean;
    loading?: boolean;
    error?: string | null;
    onConfirm: () => void;
    onCancel: () => void;
}

export const PurchaseRequestSubmitDialog = ({ open, loading, error, onConfirm, onCancel }: PurchaseRequestSubmitDialogProps) => {
    return (
        <ProcurementConfirmDialog
            open={open}
            title="Submit purchase request?"
            description={error ? <span className="proc-dialog__error">{error}</span> : "Submitting locks the request for editing and sends it for approval."}
            confirmLabel="Submit"
            cancelLabel="Cancel"
            tone="primary"
            loading={loading}
            onConfirm={onConfirm}
            onCancel={onCancel}
        />
    );
};

export default PurchaseRequestSubmitDialog;