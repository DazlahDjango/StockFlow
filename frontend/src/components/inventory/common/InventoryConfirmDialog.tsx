import { type FC, type ReactNode } from "react";
import { AlertCircle } from "lucide-react";

interface InventoryConfirmDialogProps {
    isOpen: boolean;
    title: string;
    description: ReactNode;
    confirmLabel?: string;
    cancelLabel?: string;
    isDestructive?: boolean;
    isLoading?: boolean;
    onConfirm: () => void;
    onCancel: () => void;
}

export const InventoryConfirmDialog: FC<InventoryConfirmDialogProps> = ({
    isOpen,
    title,
    description,
    confirmLabel = "Confirm",
    cancelLabel = "Cancel",
    isDestructive = false,
    isLoading = false,
    onConfirm,
    onCancel,
}) => {
    if (!isOpen) return null;

    return (
        <div className="inv-dialog-overlay">
            <div className="inv-dialog-content">
                <div className="inv-dialog-header">
                    <div className={`inv-dialog-icon ${isDestructive ? "inv-text-danger" : "inv-text-warning"}`}>
                        <AlertCircle size={24} />
                    </div>
                    <h3 className="inv-dialog-title">{title}</h3>
                </div>
                <div className="inv-dialog-body">{description}</div>
                <div className="inv-dialog-footer">
                    <button type="button" className="inv-btn inv-btn-secondary" onClick={onCancel} disabled={isLoading}>
                        {cancelLabel}
                    </button>
                    <button
                        type="button"
                        className={`inv-btn ${isDestructive ? "inv-btn-danger" : "inv-btn-primary"}`}
                        onClick={onConfirm}
                        disabled={isLoading}
                    >
                        {isLoading ? "Processing..." : confirmLabel}
                    </button>
                </div>
            </div>
        </div>
    );
};

export default InventoryConfirmDialog;