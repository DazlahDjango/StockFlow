// frontend/src/components/catalog/common/CatalogConfirmDialog.tsx

import { useEffect, useRef, type ReactNode } from "react";
import { TriangleAlert, X } from "lucide-react";

export interface CatalogConfirmDialogProps {
    isOpen: boolean;
    title: string;
    description: string;
    confirmLabel?: string;
    cancelLabel?: string;
    isDestructive?: boolean;
    isLoading?: boolean;
    onConfirm: () => void;
    onCancel: () => void;
    children?: ReactNode; // <--- Added this
}

export const CatalogConfirmDialog = ({
    isOpen,
    title,
    description,
    confirmLabel = "Confirm",
    cancelLabel = "Cancel",
    isDestructive = false,
    isLoading = false,
    onConfirm,
    onCancel,
    children, // <--- Added this
}: CatalogConfirmDialogProps) => {
    const cancelRef = useRef<HTMLButtonElement>(null);

    useEffect(() => {
        if (isOpen) {
            cancelRef.current?.focus();
        }
    }, [isOpen]);

    if (!isOpen) return null;

    return (
        <div className="cat-dialog-overlay">
            <div className="cat-dialog-content" role="dialog" aria-modal="true" aria-labelledby="cat-dialog-title">
                <button className="cat-dialog-close" onClick={onCancel} aria-label="Close dialog">
                    <X size={18} />
                </button>

                <div className={`cat-dialog-icon-wrapper ${isDestructive ? "cat-dialog-icon-danger" : ""}`}>
                    <TriangleAlert size={24} />
                </div>

                <h2 id="cat-dialog-title" className="cat-dialog-title">{title}</h2>
                <p className="cat-dialog-description">{description}</p>

                {children && <div className="cat-dialog-children">{children}</div>}

                <div className="cat-dialog-actions">
                    <button
                        ref={cancelRef}
                        className="cat-btn cat-btn-secondary"
                        onClick={onCancel}
                        disabled={isLoading}
                    >
                        {cancelLabel}
                    </button>
                    <button
                        className={`cat-btn ${isDestructive ? "cat-btn-danger" : "cat-btn-primary"}`}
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

export default CatalogConfirmDialog;