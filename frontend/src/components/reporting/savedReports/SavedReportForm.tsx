// frontend/src/components/reporting/savedReports/SavedReportForm.tsx

import { useState } from "react";
import SavedReportFormFields from "./SavedReportFormFields";
import { useReportDefinitions } from "@/hooks/reporting/useReportDefinitions";
import type { SavedReportCreateRequest, SavedReportUpdateRequest } from "@/types/reporting";

export interface SavedReportFormProps {
    initial?: Partial<SavedReportCreateRequest & SavedReportUpdateRequest>;
    editing?: boolean;
    submitting?: boolean;
    error?: string | null;
    onSubmit: (payload: Partial<SavedReportCreateRequest & SavedReportUpdateRequest>) => void;
    onCancel?: () => void;
    className?: string;
}

const SavedReportForm = ({ initial, editing = false, submitting = false, error = null, onSubmit, onCancel, className = "" }: SavedReportFormProps) => {
    const { categories } = useReportDefinitions();
    const [values, setValues] = useState<Partial<SavedReportCreateRequest & SavedReportUpdateRequest>>(initial ?? {});

    const handleSubmit = (event: React.FormEvent) => {
        event.preventDefault();
        onSubmit(values);
    };

    return (
        <form className={`rpt-saved-form ${className}`.trim()} onSubmit={handleSubmit}>
            <SavedReportFormFields values={values} onChange={setValues} categories={categories} editing={editing} />
            {error && <p className="rpt-saved-form__error">{error}</p>}
            <footer className="rpt-saved-form__footer">
                {onCancel && (
                    <button type="button" className="rpt-btn rpt-btn--secondary" onClick={onCancel} disabled={submitting}>
                        Cancel
                    </button>
                )}
                <button type="submit" className="rpt-btn rpt-btn--primary" disabled={submitting || !values.name || (!editing && !values.report_key)}>
                    {submitting ? "Saving…" : editing ? "Save changes" : "Create saved report"}
                </button>
            </footer>
        </form>
    );
};

export default SavedReportForm;