// frontend/src/components/reporting/common/ConfirmActionDialog.tsx

import { LuX } from "react-icons/lu";
import type { ReactNode } from "react";

export interface ConfirmActionDialogProps {
    open: boolean;
    title: string;
    description?: string;
    confirmLabel?: string;
    cancelLabel?: string;
    tone?: "default" | "danger";
    loading?: boolean;
    onConfirm: () => void;
    onCancel: () => void;
    children?: ReactNode;
    className?: string;
}

const ConfirmActionDialog = ({ open, title, description, confirmLabel = "Confirm", cancelLabel = "Cancel", tone = "default", loading = false, onConfirm, onCancel, children, className = "" }: ConfirmActionDialogProps) => {
    if (!open) return null;
    const confirmClass = tone === "danger" ? "rpt-btn--danger" : "rpt-btn--primary";
    return (
        <div className={`rpt-dialog-backdrop ${className}`.trim()} role="dialog" aria-modal="true" aria-labelledby="rpt-confirm-title">
            <div className="rpt-dialog">
                <header className="rpt-dialog__header">
                    <h3 id="rpt-confirm-title" className="rpt-dialog__title">{title}</h3>
                    <button type="button" className="rpt-icon-btn" onClick={onCancel} aria-label="Close dialog" disabled={loading}>
                        <LuX size={16} />
                    </button>
                </header>
                <div className="rpt-dialog__body">
                    {description && <p className="rpt-dialog__description">{description}</p>}
                    {children}
                </div>
                <footer className="rpt-dialog__footer">
                    <button type="button" className="rpt-btn rpt-btn--secondary" onClick={onCancel} disabled={loading}>
                        {cancelLabel}
                    </button>
                    <button type="button" className={`rpt-btn ${confirmClass}`} onClick={onConfirm} disabled={loading}>
                        {loading ? "Working…" : confirmLabel}
                    </button>
                </footer>
            </div>
        </div>
    );
};

export default ConfirmActionDialog;