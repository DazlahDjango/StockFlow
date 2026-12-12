import { ProcurementConfirmDialog } from "@/components/procurement/common";

interface PurchaseOrderSubmitDialogProps {
    open: boolean;
    loading?: boolean;
    error?: string | null;
    onConfirm: () => void;
    onCancel: () => void;
}

export const PurchaseOrderSubmitDialog = ({ open, loading, error, onConfirm, onCancel }: PurchaseOrderSubmitDialogProps) => {
    return (
        <ProcurementConfirmDialog
            open={open}
            title="Submit purchase order?"
            description={error ? <span className="proc-dialog__error">{error}</span> : "Submitting locks the order for editing and sends it for approval."}
            confirmLabel="Submit"
            cancelLabel="Cancel"
            tone="primary"
            loading={loading}
            onConfirm={onConfirm}
            onCancel={onCancel}
        />
    );
};

export default PurchaseOrderSubmitDialog;