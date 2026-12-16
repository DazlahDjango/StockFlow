// frontend/src/components/reporting/savedReports/SaveReportDialog.tsx

import { useState } from "react";
import { X, Bookmark } from "lucide-react";
import { useSavedReports } from "@/hooks/reporting/useSavedReports";
import { useReportDefinitions } from "@/hooks/reporting/useReportDefinitions";
import type { SavedReport, SavedReportCreateRequest } from "@/types/reporting";
import type { SavedReportVisibility } from "@/constants/api/reporting";

export interface SaveReportDialogProps {
    open: boolean;
    slug: string;
    reportKey: string;
    params?: Record<string, unknown>;
    filters?: Record<string, unknown>;
    suggestedName?: string;
    onSaved?: (report: SavedReport) => void;
    onClose: () => void;
    className?: string;
}

const SaveReportDialog = ({ open, slug, reportKey, params, filters, suggestedName, onSaved, onClose, className = "" }: SaveReportDialogProps) => {
    const { create, createLoading, createError, clearErrors } = useSavedReports({ slug });
    const { byKey } = useReportDefinitions();
    const definition = byKey(reportKey);
    const [name, setName] = useState(suggestedName ?? definition?.label ?? reportKey);
    const [description, setDescription] = useState("");
    const [visibility, setVisibility] = useState<SavedReportVisibility>("private");
    const [isDefault, setIsDefault] = useState(false);
    const [localError, setLocalError] = useState<string | null>(null);

    if (!open) return null;

    const handleSubmit = async (event: React.FormEvent) => {
        event.preventDefault();
        setLocalError(null);
        clearErrors();
        const payload: SavedReportCreateRequest = {
            report_key: reportKey,
            name: name.trim(),
            description: description.trim(),
            category: definition?.category ?? "",
            visibility,
            parameters: params ?? null,
            filters: filters ?? null,
            is_default: isDefault,
        };
        try {
            const report = await create(payload);
            onSaved?.(report);
            onClose();
        } catch (error) {
            setLocalError(error instanceof Error ? error.message : "Failed to save report.");
        }
    };

    return (
        <div className={`rpt-dialog-backdrop ${className}`.trim()} role="dialog" aria-modal="true" aria-labelledby="rpt-save-report-title">
            <div className="rpt-dialog rpt-dialog--md">
                <header className="rpt-dialog__header">
                    <h3 id="rpt-save-report-title" className="rpt-dialog__title">Save report preset</h3>
                    <button type="button" className="rpt-icon-btn" onClick={onClose} aria-label="Close dialog" disabled={createLoading}>
                        <X size={16} />
                    </button>
                </header>
                <form className="rpt-dialog__body" onSubmit={handleSubmit}>
                    <label className="rpt-field">
                        <span className="rpt-field__label">Name</span>
                        <input
                            type="text"
                            className="rpt-input"
                            value={name}
                            onChange={(e) => setName(e.target.value)}
                            required
                        />
                    </label>
                    <label className="rpt-field">
                        <span className="rpt-field__label">Description</span>
                        <textarea
                            className="rpt-input rpt-input--textarea"
                            value={description}
                            onChange={(e) => setDescription(e.target.value)}
                            rows={2}
                        />
                    </label>
                    <label className="rpt-field">
                        <span className="rpt-field__label">Visibility</span>
                        <select
                            className="rpt-select"
                            value={visibility}
                            onChange={(e) => setVisibility(e.target.value as SavedReportVisibility)}
                        >
                            <option value="private">Private</option>
                            <option value="tenant">Shared with tenant</option>
                        </select>
                    </label>
                    <label className="rpt-field rpt-field--checkbox">
                        <input type="checkbox" checked={isDefault} onChange={(e) => setIsDefault(e.target.checked)} />
                        <span>Set as default for this report</span>
                    </label>
                    {(localError || createError) && <p className="rpt-dialog__error">{localError ?? createError}</p>}
                    <footer className="rpt-dialog__footer">
                        <button type="button" className="rpt-btn rpt-btn--secondary" onClick={onClose} disabled={createLoading}>
                            Cancel
                        </button>
                        <button type="submit" className="rpt-btn rpt-btn--primary" disabled={createLoading || !name.trim()}>
                            <Bookmark size={14} />
                            <span>{createLoading ? "Saving…" : "Save preset"}</span>
                        </button>
                    </footer>
                </form>
            </div>
        </div>
    );
};

export default SaveReportDialog;