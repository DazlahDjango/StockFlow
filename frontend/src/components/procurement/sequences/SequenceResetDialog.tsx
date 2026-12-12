import { ProcurementConfirmDialog } from "@/components/procurement/common";

interface SequenceResetDialogProps {
    open: boolean;
    loading?: boolean;
    error?: string | null;
    onConfirm: () => void;
    onCancel: () => void;
}

export const SequenceResetDialog = ({ open, loading, error, onConfirm, onCancel }: SequenceResetDialogProps) => {
    return (
        <ProcurementConfirmDialog
            open={open}
            title="Reset sequence?"
            description={error ? <span className="proc-dialog__error">{error}</span> : "Resetting sets the counter back to 1. Already issued references are unaffected."}
            confirmLabel="Reset"
            cancelLabel="Cancel"
            tone="warning"
            loading={loading}
            onConfirm={onConfirm}
            onCancel={onCancel}
        />
    );
};

export default SequenceResetDialog;