// frontend/src/components/sales/common/SalesConfirmDialog.tsx

import { AlertTriangle } from "lucide-react";
import type { ReactNode } from "react";
import { SalesLoadingIndicator } from "./SalesLoadingIndicator";

interface SalesConfirmDialogProps {
    isOpen: boolean;
    onClose: () => void;
    onConfirm: () => void;
    title: string;
    description: string | ReactNode;
    confirmLabel?: string;
    cancelLabel?: string;
    variant?: "danger" | "primary" | "warning";
    isLoading?: boolean;
}

export const SalesConfirmDialog = ({
    isOpen,
    onClose,
    onConfirm,
    title,
    description,
    confirmLabel = "Confirm",
    cancelLabel = "Cancel",
    variant = "primary",
    isLoading = false,
}: SalesConfirmDialogProps) => {
    if (!isOpen) return null;

    const confirmBtnClass = `sls-btn sls-btn-${variant === "danger" ? "danger" : variant === "warning" ? "warning" : "primary"}`;

    return (
        <div className="sls-dialog-overlay" role="presentation" onClick={onClose}>
            <div className="sls-dialog-content" role="dialog" aria-modal="true" onClick={(e) => e.stopPropagation()}>
                <div className="sls-dialog-header">
                    {variant === "danger" && <AlertTriangle size={24} className="sls-icon-danger" />}
                    <h3 className="sls-dialog-title">{title}</h3>
                </div>
                <div className="sls-dialog-body">
                    {description}
                </div>
                <div className="sls-dialog-actions">
                    <button type="button" className="sls-btn sls-btn-secondary" onClick={onClose} disabled={isLoading}>
                        {cancelLabel}
                    </button>
                    <button type="button" className={confirmBtnClass} onClick={onConfirm} disabled={isLoading}>
                        {isLoading ? <SalesLoadingIndicator size="sm" /> : null}
                        {confirmLabel}
                    </button>
                </div>
            </div>
        </div>
    );
};

export default SalesConfirmDialog;