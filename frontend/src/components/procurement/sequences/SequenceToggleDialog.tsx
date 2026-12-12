import { ProcurementConfirmDialog } from "@/components/procurement/common";

interface SequenceToggleDialogProps {
    open: boolean;
    currentlyActive: boolean;
    loading?: boolean;
    error?: string | null;
    onConfirm: () => void;
    onCancel: () => void;
}

export const SequenceToggleDialog = ({ open, currentlyActive, loading, error, onConfirm, onCancel }: SequenceToggleDialogProps) => {
    const title = currentlyActive ? "Disable sequence?" : "Enable sequence?";
    const description = error ? <span className="proc-dialog__error">{error}</span> : currentlyActive ? "A disabled sequence cannot issue new references." : "Enabling allows the sequence to issue references again.";
    return (
        <ProcurementConfirmDialog
            open={open}
            title={title}
            description={description}
            confirmLabel={currentlyActive ? "Disable" : "Enable"}
            cancelLabel="Cancel"
            tone={currentlyActive ? "danger" : "primary"}
            loading={loading}
            onConfirm={onConfirm}
            onCancel={onCancel}
        />
    );
};

export default SequenceToggleDialog;