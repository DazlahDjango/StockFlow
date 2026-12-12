import { ProcurementConfirmDialog } from "@/components/procurement/common";

interface SequenceDeleteDialogProps {
    open: boolean;
    loading?: boolean;
    error?: string | null;
    onConfirm: () => void;
    onCancel: () => void;
}

export const SequenceDeleteDialog = ({ open, loading, error, onConfirm, onCancel }: SequenceDeleteDialogProps) => {
    return (
        <ProcurementConfirmDialog
            open={open}
            title="Delete sequence"
            description={error ? <span className="proc-dialog__error">{error}</span> : "This soft-deletes the sequence. Default sequences will be recreated automatically on next use."}
            confirmLabel="Delete"
            cancelLabel="Keep"
            tone="danger"
            loading={loading}
            onConfirm={onConfirm}
            onCancel={onCancel}
        />
    );
};

export default SequenceDeleteDialog;