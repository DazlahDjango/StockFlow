import { TriangleAlert, X } from "lucide-react";

interface WarehouseConfirmDialogProps {
    isOpen: boolean;
    title: string;
    description: string;
    confirmLabel?: string;
    cancelLabel?: string;
    isDestructive?: boolean;
    onConfirm: () => void;
    onCancel: () => void;
    loading?: boolean;
}

export const WarehouseConfirmDialog = ({
    isOpen,
    title,
    description,
    confirmLabel = "Confirm",
    cancelLabel = "Cancel",
    isDestructive = false,
    onConfirm,
    onCancel,
    loading = false
}: WarehouseConfirmDialogProps) => {
    if (!isOpen) return null;

    return (
        <div className="war-dialog-overlay">
            <div className="war-dialog">
                <div className="war-dialog-header">
                    <div className={`war-dialog-icon ${isDestructive ? "war-text-danger" : "war-text-warning"}`}>
                        <TriangleAlert size={20} />
                    </div>
                    <h3 className="war-dialog-title">{title}</h3>
                    <button className="war-icon-btn" onClick={onCancel} disabled={loading}>
                        <X size={16} />
                    </button>
                </div>
                <div className="war-dialog-body">
                    <p className="war-text-secondary">{description}</p>
                </div>
                <div className="war-dialog-footer">
                    <button className="war-btn-secondary" onClick={onCancel} disabled={loading}>
                        {cancelLabel}
                    </button>
                    <button
                        className={isDestructive ? "war-btn-danger" : "war-btn-primary"}
                        onClick={onConfirm}
                        disabled={loading}
                    >
                        {loading ? "Processing..." : confirmLabel}
                    </button>
                </div>
            </div>
        </div>
    );
};

export default WarehouseConfirmDialog;