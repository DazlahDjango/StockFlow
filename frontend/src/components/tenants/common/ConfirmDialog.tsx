import { useCallback, useEffect, useRef } from "react";
import type { ReactNode } from "react";
import { LuX } from "react-icons/lu";

type ConfirmDialogVariant = "danger" | "primary";

type ConfirmDialogProps = {
    open: boolean;
    title: string;
    description?: ReactNode;
    confirmLabel: string;
    cancelLabel?: string;
    variant?: ConfirmDialogVariant;
    isSubmitting?: boolean;
    onConfirm: () => void;
    onCancel: () => void;
};

export const ConfirmDialog = ({
    open,
    title,
    description,
    confirmLabel,
    cancelLabel = "Cancel",
    variant = "danger",
    isSubmitting = false,
    onConfirm,
    onCancel,
}: ConfirmDialogProps) => {
    const cancelRef = useRef<HTMLButtonElement | null>(null);

    useEffect(() => {
        if (!open) return;
        cancelRef.current?.focus();
        const onKeyDown = (event: KeyboardEvent) => {
            if (event.key === "Escape" && !isSubmitting) onCancel();
        };
        document.addEventListener("keydown", onKeyDown);
        return () => document.removeEventListener("keydown", onKeyDown);
    }, [open, isSubmitting, onCancel]);

    const handleConfirm = useCallback(() => {
        if (!isSubmitting) onConfirm();
    }, [isSubmitting, onConfirm]);

    if (!open) return null;

    return (
        <div className="sf-dialog__backdrop" role="presentation" onClick={(event) => { if (event.target === event.currentTarget && !isSubmitting) onCancel(); }}>
            <div className="sf-dialog" role="dialog" aria-modal="true" aria-labelledby="sf-confirm-title">
                <div className="sf-dialog__header">
                    <h2 id="sf-confirm-title" className="sf-dialog__title">{title}</h2>
                    <button type="button" className="sf-icon-button" onClick={onCancel} aria-label="Close dialog" disabled={isSubmitting}>
                        <LuX size={18} />
                    </button>
                </div>
                {description ? <div className="sf-dialog__body">{description}</div> : null}
                <div className="sf-dialog__footer">
                    <button ref={cancelRef} type="button" className="sf-button sf-button--secondary" onClick={onCancel} disabled={isSubmitting}>{cancelLabel}</button>
                    <button type="button" className={`sf-button ${variant === "danger" ? "sf-button--danger" : "sf-button--primary"}`} onClick={handleConfirm} disabled={isSubmitting}>
                        {isSubmitting ? "Working..." : confirmLabel}
                    </button>
                </div>
            </div>
        </div>
    );
};