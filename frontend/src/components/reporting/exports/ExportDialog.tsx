// frontend/src/components/reporting/exports/ExportDialog.tsx

import { useState } from "react";
import { X, Download } from "lucide-react";
import ExportFormatPicker from "./ExportFormatPicker";
import ExportParamsForm from "./ExportParamsForm";
import { REPORTING_EXPORT_DEFAULT_RETENTION_DAYS, REPORTING_EXPORT_MAX_RETENTION_DAYS } from "@/constants/api/reporting";
import type { ExportFormat } from "@/constants/api/reporting";
import { useReportExport } from "@/hooks/reporting/useReportExport";
import { useExports } from "@/hooks/reporting/useExports";
import ReportKeyBadge from "../reports/ReportKeyBadge";

export interface ExportDialogProps {
    open: boolean;
    slug: string;
    reportKey: string;
    reportLabel?: string;
    initialParams?: Record<string, unknown>;
    onClose: () => void;
    onCreated?: () => void;
    className?: string;
}

const ExportDialog = ({ open, slug, reportKey, reportLabel, initialParams, onClose, onCreated, className = "" }: ExportDialogProps) => {
    const { exportNow, creating, error } = useReportExport({ slug });
    const { loadJobs } = useExports({ slug });
    const [format, setFormat] = useState<ExportFormat>("csv");
    const [params, setParams] = useState<Record<string, unknown>>(initialParams ?? {});
    const [retentionDays, setRetentionDays] = useState<number>(REPORTING_EXPORT_DEFAULT_RETENTION_DAYS);

    if (!open) return null;

    const handleSubmit = async () => {
        try {
            await exportNow(reportKey, format, params);
            await loadJobs();
            onCreated?.();
            onClose();
        } catch {
            return;
        }
    };

    return (
        <div className={`rpt-dialog-backdrop ${className}`.trim()} role="dialog" aria-modal="true" aria-labelledby="rpt-export-dialog-title">
            <div className="rpt-dialog rpt-dialog--lg">
                <header className="rpt-dialog__header">
                    <div>
                        <h3 id="rpt-export-dialog-title" className="rpt-dialog__title">Export report</h3>
                        <p className="rpt-dialog__subtitle">{reportLabel ?? reportKey}</p>
                    </div>
                    <button type="button" className="rpt-icon-btn" onClick={onClose} aria-label="Close dialog" disabled={creating}>
                        <X size={16} />
                    </button>
                </header>
                <div className="rpt-dialog__body">
                    <div className="rpt-dialog__field">
                        <span className="rpt-field__label">Report</span>
                        <ReportKeyBadge reportKey={reportKey} label={reportLabel} />
                    </div>
                    <div className="rpt-dialog__field">
                        <span className="rpt-field__label">Format</span>
                        <ExportFormatPicker value={format} onChange={setFormat} />
                    </div>
                    <div className="rpt-dialog__field">
                        <span className="rpt-field__label">Parameters</span>
                        <ExportParamsForm params={params} onChange={setParams} />
                    </div>
                    <div className="rpt-dialog__field">
                        <label className="rpt-field__label" htmlFor="rpt-export-retention">File retention (days)</label>
                        <input
                            id="rpt-export-retention"
                            type="number"
                            className="rpt-input"
                            min={1}
                            max={REPORTING_EXPORT_MAX_RETENTION_DAYS}
                            value={retentionDays}
                            onChange={(e) => setRetentionDays(Math.max(1, Math.min(REPORTING_EXPORT_MAX_RETENTION_DAYS, Number(e.target.value) || 1)))}
                        />
                    </div>
                    {error && <p className="rpt-dialog__error">{error}</p>}
                </div>
                <footer className="rpt-dialog__footer">
                    <button type="button" className="rpt-btn rpt-btn--secondary" onClick={onClose} disabled={creating}>
                        Cancel
                    </button>
                    <button type="button" className="rpt-btn rpt-btn--primary" onClick={handleSubmit} disabled={creating}>
                        <Download size={14} />
                        <span>{creating ? "Creating…" : "Create export"}</span>
                    </button>
                </footer>
            </div>
        </div>
    );
};

export default ExportDialog;