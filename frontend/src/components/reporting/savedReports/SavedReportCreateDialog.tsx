// frontend/src/components/reporting/savedReports/SavedReportCreateDialog.tsx

import { useState } from "react";
import { X } from "lucide-react";
import SavedReportForm from "./SavedReportForm";
import { useSavedReports } from "@/hooks/reporting/useSavedReports";
import type { SavedReport, SavedReportCreateRequest } from "@/types/reporting";

export interface SavedReportCreateDialogProps {
    open: boolean;
    slug: string;
    initial?: Partial<SavedReportCreateRequest>;
    onCreated?: (report: SavedReport) => void;
    onClose: () => void;
    className?: string;
}

const SavedReportCreateDialog = ({ open, slug, initial, onCreated, onClose, className = "" }: SavedReportCreateDialogProps) => {
    const { create, createLoading, createError, clearErrors } = useSavedReports({ slug });
    const [localError, setLocalError] = useState<string | null>(null);

    if (!open) return null;

    const handleSubmit = async (payload: Partial<SavedReportCreateRequest>) => {
        setLocalError(null);
        clearErrors();
        try {
            const report = await create(payload as SavedReportCreateRequest);
            onCreated?.(report);
            onClose();
        } catch (error) {
            setLocalError(error instanceof Error ? error.message : "Failed to save report.");
        }
    };

    return (
        <div className={`rpt-dialog-backdrop ${className}`.trim()} role="dialog" aria-modal="true" aria-labelledby="rpt-saved-create-title">
            <div className="rpt-dialog rpt-dialog--lg">
                <header className="rpt-dialog__header">
                    <h3 id="rpt-saved-create-title" className="rpt-dialog__title">Save report</h3>
                    <button type="button" className="rpt-icon-btn" onClick={onClose} aria-label="Close dialog" disabled={createLoading}>
                        <X size={16} />
                    </button>
                </header>
                <div className="rpt-dialog__body">
                    <SavedReportForm
                        initial={initial}
                        submitting={createLoading}
                        error={localError ?? createError}
                        onSubmit={handleSubmit}
                        onCancel={onClose}
                    />
                </div>
            </div>
        </div>
    );
};

export default SavedReportCreateDialog;