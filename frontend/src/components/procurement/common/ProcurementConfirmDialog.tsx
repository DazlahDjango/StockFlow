import { useEffect, type ReactNode } from "react";
import { AlertTriangle, X } from "lucide-react";

interface ProcurementConfirmDialogProps {
    open: boolean;
    title: string;
    description?: ReactNode;
    confirmLabel?: string;
    cancelLabel?: string;
    tone?: "danger" | "warning" | "primary";
    loading?: boolean;
    onConfirm: () => void;
    onCancel: () => void;
}

export const ProcurementConfirmDialog = ({ open, title, description, confirmLabel = "Confirm", cancelLabel = "Cancel", tone = "primary", loading = false, onConfirm, onCancel }: ProcurementConfirmDialogProps) => {
    useEffect(() => {
        if (!open) {
            return;
        }
        const handler = (event: KeyboardEvent) => {
            if (event.key === "Escape" && !loading) {
                onCancel();
            }
        };
        window.addEventListener("keydown", handler);
        return () => window.removeEventListener("keydown", handler);
    }, [open, loading, onCancel]);

    if (!open) {
        return null;
    }

    return (
        <div className="proc-dialog-overlay" role="dialog" aria-modal="true" aria-labelledby="proc-confirm-title">
            <div className={`proc-dialog proc-dialog--${tone}`}>
                <header className="proc-dialog__header">
                    <div className="proc-dialog__icon">
                        <AlertTriangle size={18} />
                    </div>
                    <h2 id="proc-confirm-title" className="proc-dialog__title">{title}</h2>
                    <button type="button" className="proc-dialog__close" onClick={onCancel} disabled={loading} aria-label="Close dialog">
                        <X size={16} />
                    </button>
                </header>
                {description ? <div className="proc-dialog__body">{description}</div> : null}
                <footer className="proc-dialog__footer">
                    <button type="button" className="proc-btn proc-btn--ghost" onClick={onCancel} disabled={loading}>
                        {cancelLabel}
                    </button>
                    <button type="button" className={`proc-btn proc-btn--${tone}`} onClick={onConfirm} disabled={loading}>
                        {loading ? "Working..." : confirmLabel}
                    </button>
                </footer>
            </div>
        </div>
    );
};

export default ProcurementConfirmDialog;