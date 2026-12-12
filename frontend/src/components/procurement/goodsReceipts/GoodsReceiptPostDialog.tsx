import { ProcurementConfirmDialog } from "@/components/procurement/common";

interface GoodsReceiptPostDialogProps {
    open: boolean;
    loading?: boolean;
    error?: string | null;
    onConfirm: () => void;
    onCancel: () => void;
}

export const GoodsReceiptPostDialog = ({ open, loading, error, onConfirm, onCancel }: GoodsReceiptPostDialogProps) => {
    return (
        <ProcurementConfirmDialog
            open={open}
            title="Post goods receipt to inventory?"
            description={error ? <span className="proc-dialog__error">{error}</span> : "Posting writes stock movements to inventory and cannot be undone without a reversal."}
            confirmLabel="Post"
            cancelLabel="Cancel"
            tone="primary"
            loading={loading}
            onConfirm={onConfirm}
            onCancel={onCancel}
        />
    );
};

export default GoodsReceiptPostDialog;