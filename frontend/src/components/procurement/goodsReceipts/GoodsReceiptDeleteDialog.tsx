import { ProcurementConfirmDialog } from "@/components/procurement/common";

interface GoodsReceiptDeleteDialogProps {
    open: boolean;
    loading?: boolean;
    error?: string | null;
    onConfirm: () => void;
    onCancel: () => void;
}

export const GoodsReceiptDeleteDialog = ({ open, loading, error, onConfirm, onCancel }: GoodsReceiptDeleteDialogProps) => {
    return (
        <ProcurementConfirmDialog
            open={open}
            title="Delete goods receipt"
            description={error ? <span className="proc-dialog__error">{error}</span> : "This soft-deletes the receipt. Only drafts can be deleted."}
            confirmLabel="Delete"
            cancelLabel="Keep"
            tone="danger"
            loading={loading}
            onConfirm={onConfirm}
            onCancel={onCancel}
        />
    );
};

export default GoodsReceiptDeleteDialog;