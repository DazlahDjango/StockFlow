// frontend/src/components/reporting/savedReports/SavedReportFormFields.tsx

import type { SavedReportCreateRequest, SavedReportUpdateRequest } from "@/types/reporting";
import type { SavedReportVisibility } from "@/constants/api/reporting";

export interface SavedReportFormFieldsProps {
    values: Partial<SavedReportCreateRequest & SavedReportUpdateRequest>;
    onChange: (next: Partial<SavedReportCreateRequest & SavedReportUpdateRequest>) => void;
    categories: string[];
    editing?: boolean;
    className?: string;
}

const SavedReportFormFields = ({ values, onChange, categories, editing = false, className = "" }: SavedReportFormFieldsProps) => (
    <div className={`rpt-saved-form-fields ${className}`.trim()}>
        {!editing && (
            <label className="rpt-field">
                <span className="rpt-field__label">Report key</span>
                <input
                    type="text"
                    className="rpt-input"
                    value={values.report_key ?? ""}
                    onChange={(e) => onChange({ ...values, report_key: e.target.value })}
                    placeholder="e.g. accounts.users.summary"
                    readOnly={editing}
                    aria-label="Report key"
                />
            </label>
        )}
        <label className="rpt-field">
            <span className="rpt-field__label">Name</span>
            <input
                type="text"
                className="rpt-input"
                value={values.name ?? ""}
                onChange={(e) => onChange({ ...values, name: e.target.value })}
                placeholder="Give this saved report a name"
                aria-label="Name"
            />
        </label>
        <label className="rpt-field">
            <span className="rpt-field__label">Description</span>
            <textarea
                className="rpt-input rpt-input--textarea"
                value={values.description ?? ""}
                onChange={(e) => onChange({ ...values, description: e.target.value })}
                placeholder="Optional description"
                rows={2}
                aria-label="Description"
            />
        </label>
        <label className="rpt-field">
            <span className="rpt-field__label">Category</span>
            <select
                className="rpt-select"
                value={values.category ?? ""}
                onChange={(e) => onChange({ ...values, category: e.target.value })}
                aria-label="Category"
            >
                <option value="">No category</option>
                {categories.map((category) => (
                    <option key={category} value={category}>{category}</option>
                ))}
            </select>
        </label>
        <label className="rpt-field">
            <span className="rpt-field__label">Visibility</span>
            <select
                className="rpt-select"
                value={values.visibility ?? "private"}
                onChange={(e) => onChange({ ...values, visibility: e.target.value as SavedReportVisibility })}
                aria-label="Visibility"
            >
                <option value="private">Private</option>
                <option value="tenant">Shared with tenant</option>
                <option value="role">Shared with role</option>
            </select>
        </label>
        <label className="rpt-field rpt-field--checkbox">
            <input
                type="checkbox"
                checked={Boolean(values.is_default)}
                onChange={(e) => onChange({ ...values, is_default: e.target.checked })}
            />
            <span>Set as default for this report</span>
        </label>
    </div>
);

export default SavedReportFormFields;