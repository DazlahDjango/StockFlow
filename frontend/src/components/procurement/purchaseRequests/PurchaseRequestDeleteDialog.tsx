import { ProcurementConfirmDialog } from "@/components/procurement/common";

interface PurchaseRequestDeleteDialogProps {
    open: boolean;
    loading?: boolean;
    error?: string | null;
    onConfirm: () => void;
    onCancel: () => void;
}

export const PurchaseRequestDeleteDialog = ({ open, loading, error, onConfirm, onCancel }: PurchaseRequestDeleteDialogProps) => {
    return (
        <ProcurementConfirmDialog
            open={open}
            title="Delete purchase request"
            description={error ? <span className="proc-dialog__error">{error}</span> : "This soft-deletes the request. Only drafts can be deleted."}
            confirmLabel="Delete"
            cancelLabel="Keep"
            tone="danger"
            loading={loading}
            onConfirm={onConfirm}
            onCancel={onCancel}
        />
    );
};

export default PurchaseRequestDeleteDialog;