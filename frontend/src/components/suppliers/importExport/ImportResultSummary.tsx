// frontend/src/components/suppliers/importExport/ImportResultSummary.tsx

import type { SupplierImportResponse } from "@/types/suppliers";
import { summarizeImportResult } from "@/utils/suppliers";
import { CheckCircle, AlertCircle, Download } from "lucide-react";

interface ImportResultSummaryProps {
    result: SupplierImportResponse;
    onDownloadErrors?: () => void;
}

const ImportResultSummary = ({ result, onDownloadErrors }: ImportResultSummaryProps) => {
    const hasErrors = result.errors.length > 0;

    return (
        <div className="sup-import-summary">
            <div className={`sup-alert ${hasErrors ? "sup-alert--warning" : "sup-alert--success"}`}>
                <div className="sup-alert__icon">
                    {hasErrors ? <AlertCircle size={24} /> : <CheckCircle size={24} />}
                </div>
                <div className="sup-alert__content">
                    <h4 className="sup-alert__title">{summarizeImportResult(result)}</h4>
                    <p className="sup-alert__desc">
                        {hasErrors
                            ? "Some rows could not be imported due to validation errors. Please review the errors below."
                            : "All rows were imported successfully."}
                    </p>
                </div>
            </div>

            {hasErrors && (
                <div className="sup-mt-4">
                    <div className="sup-flex-align-center sup-justify-between sup-mb-2">
                        <h4 className="sup-text-sm sup-text-danger sup-font-medium">Import Errors ({result.errors.length})</h4>
                        {onDownloadErrors && (
                            <button type="button" className="sup-btn sup-btn--secondary sup-btn--sm" onClick={onDownloadErrors}>
                                <Download size={14} /> Download Error Report
                            </button>
                        )}
                    </div>
                    <div className="sup-table-wrapper">
                        <table className="sup-table">
                            <thead>
                                <tr>
                                    <th>Row #</th>
                                    <th>Code</th>
                                    <th>Error</th>
                                </tr>
                            </thead>
                            <tbody>
                                {result.errors.map((err, i) => (
                                    <tr key={i}>
                                        <td>{err.index + 1}</td>
                                        <td className="sup-font-mono">{err.code || "—"}</td>
                                        <td className="sup-text-danger">{err.message}</td>
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                    </div>
                </div>
            )}
        </div>
    );
};

export default ImportResultSummary;