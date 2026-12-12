import { ProcurementConfirmDialog } from "@/components/procurement/common";

interface PurchaseOrderCloseDialogProps {
    open: boolean;
    loading?: boolean;
    error?: string | null;
    onConfirm: () => void;
    onCancel: () => void;
}

export const PurchaseOrderCloseDialog = ({ open, loading, error, onConfirm, onCancel }: PurchaseOrderCloseDialogProps) => {
    return (
        <ProcurementConfirmDialog
            open={open}
            title="Close purchase order"
            description={error ? <span className="proc-dialog__error">{error}</span> : "Closing marks the order as complete. No further receipts can be posted."}
            confirmLabel="Close order"
            cancelLabel="Cancel"
            tone="warning"
            loading={loading}
            onConfirm={onConfirm}
            onCancel={onCancel}
        />
    );
};

export default PurchaseOrderCloseDialog;