import { ProcurementConfirmDialog } from "@/components/procurement/common";

interface PurchaseOrderDeleteDialogProps {
    open: boolean;
    loading?: boolean;
    error?: string | null;
    onConfirm: () => void;
    onCancel: () => void;
}

export const PurchaseOrderDeleteDialog = ({ open, loading, error, onConfirm, onCancel }: PurchaseOrderDeleteDialogProps) => {
    return (
        <ProcurementConfirmDialog
            open={open}
            title="Delete purchase order"
            description={error ? <span className="proc-dialog__error">{error}</span> : "This soft-deletes the order. Only drafts can be deleted."}
            confirmLabel="Delete"
            cancelLabel="Keep"
            tone="danger"
            loading={loading}
            onConfirm={onConfirm}
            onCancel={onCancel}
        />
    );
};

export default PurchaseOrderDeleteDialog;