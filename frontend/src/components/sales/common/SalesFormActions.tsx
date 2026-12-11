// frontend/src/components/sales/common/SalesFormActions.tsx

import type { ReactNode } from "react";
import { SalesLoadingIndicator } from "./SalesLoadingIndicator";

interface SalesFormActionsProps {
    submitLabel?: string;
    onCancel?: () => void;
    cancelLabel?: string;
    isSubmitting?: boolean;
    isDirty?: boolean;
    destructiveAction?: ReactNode;
    align?: "left" | "right" | "between";
}

export const SalesFormActions = ({
    submitLabel = "Save",
    onCancel,
    cancelLabel = "Cancel",
    isSubmitting = false,
    isDirty = false,
    destructiveAction,
    align = "right",
}: SalesFormActionsProps) => {
    return (
        <div className={`sls-form-actions sls-align-${align}`}>
            {destructiveAction && <div className="sls-form-actions-left">{destructiveAction}</div>}
            <div className="sls-form-actions-right">
                {onCancel && (
                    <button type="button" className="sls-btn sls-btn-secondary" onClick={onCancel} disabled={isSubmitting}>
                        {cancelLabel}
                    </button>
                )}
                <button type="submit" className="sls-btn sls-btn-primary" disabled={isSubmitting || !isDirty}>
                    {isSubmitting ? <SalesLoadingIndicator size="sm" /> : null}
                    {submitLabel}
                </button>
            </div>
        </div>
    );
};

export default SalesFormActions;