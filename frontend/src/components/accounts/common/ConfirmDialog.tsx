import React from "react";
import { AlertTriangle } from "lucide-react";

interface ConfirmDialogProps {
    isOpen: boolean;
    title: string;
    message: string | React.ReactNode;
    confirmLabel?: string;
    cancelLabel?: string;
    isDestructive?: boolean;
    onConfirm: () => void;
    onCancel: () => void;
    isLoading?: boolean;
}

export const ConfirmDialog: React.FC<ConfirmDialogProps> = ({
    isOpen,
    title,
    message,
    confirmLabel = "Confirm",
    cancelLabel = "Cancel",
    isDestructive = false,
    onConfirm,
    onCancel,
    isLoading = false,
}) => {
    if (!isOpen) return null;

    return (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4" style={{ backgroundColor: "rgba(16, 11, 26, 0.8)" }}>
            <div
                className="rounded-xl shadow-2xl max-w-md w-full p-6"
                style={{ backgroundColor: "var(--sf-surface-elevated)", border: "1px solid var(--sf-border)" }}
            >
                <div className="flex items-start gap-4">
                    {isDestructive && (
                        <div className="p-2 rounded-full shrink-0" style={{ backgroundColor: "rgba(251, 113, 133, 0.1)", color: "var(--sf-danger)" }}>
                            <AlertTriangle size={24} />
                        </div>
                    )}
                    <div>
                        <h3 style={{ color: "var(--sf-text)", fontSize: "18px", fontWeight: 600 }}>{title}</h3>
                        <div style={{ color: "var(--sf-text-secondary)", fontSize: "14px" }} className="mt-2">{message}</div>
                    </div>
                </div>
                <div className="mt-8 flex justify-end gap-3">
                    <button
                        onClick={onCancel}
                        disabled={isLoading}
                        className="px-4 py-2 text-sm font-medium rounded-md transition-colors"
                        style={{
                            backgroundColor: "var(--sf-surface)",
                            color: "var(--sf-text)",
                            border: "1px solid var(--sf-border)",
                        }}
                    >
                        {cancelLabel}
                    </button>
                    <button
                        onClick={onConfirm}
                        disabled={isLoading}
                        className="px-4 py-2 text-sm font-medium rounded-md transition-colors text-white"
                        style={{
                            backgroundColor: isDestructive ? "var(--sf-danger)" : "var(--sf-primary)",
                        }}
                    >
                        {isLoading ? "Processing..." : confirmLabel}
                    </button>
                </div>
            </div>
        </div>
    );
};

export default ConfirmDialog;