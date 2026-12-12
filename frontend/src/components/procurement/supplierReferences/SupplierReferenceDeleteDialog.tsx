import { ProcurementConfirmDialog } from "@/components/procurement/common";

interface SupplierReferenceDeleteDialogProps {
    open: boolean;
    loading?: boolean;
    error?: string | null;
    onConfirm: () => void;
    onCancel: () => void;
}

export const SupplierReferenceDeleteDialog = ({ open, loading, error, onConfirm, onCancel }: SupplierReferenceDeleteDialogProps) => {
    return (
        <ProcurementConfirmDialog
            open={open}
            title="Delete supplier reference"
            description={error ? <span className="proc-dialog__error">{error}</span> : "This soft-deletes the supplier reference record."}
            confirmLabel="Delete"
            cancelLabel="Keep"
            tone="danger"
            loading={loading}
            onConfirm={onConfirm}
            onCancel={onCancel}
        />
    );
};

export default SupplierReferenceDeleteDialog;