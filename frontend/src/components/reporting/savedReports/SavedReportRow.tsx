// frontend/src/components/reporting/savedReports/SavedReportRow.tsx

import { Share2, Star, Pencil, Trash2, Users } from "lucide-react";
import SavedReportVisibilityBadge from "./SavedReportVisibilityBadge";
import SavedReportDefaultBadge from "./SavedReportDefaultBadge";
import SavedReportRunButton from "./SavedReportRunButton";
import { formatDateTime } from "@/utils/reporting";
import ReportKeyBadge from "../reports/ReportKeyBadge";
import type { SavedReport } from "@/types/reporting";

export interface SavedReportRowProps {
    report: SavedReport;
    onRun?: (report: SavedReport) => void;
    onEdit?: (report: SavedReport) => void;
    onShare?: (report: SavedReport) => void;
    onUnshare?: (report: SavedReport) => void;
    onSetDefault?: (report: SavedReport) => void;
    onDelete?: (report: SavedReport) => void;
    runLoading?: boolean;
    className?: string;
}

const SavedReportRow = ({ report, onRun, onEdit, onShare, onUnshare, onSetDefault, onDelete, runLoading = false, className = "" }: SavedReportRowProps) => (
    <div className={`rpt-saved-row ${className}`.trim()}>
        <div className="rpt-saved-row__main">
            <div className="rpt-saved-row__title-row">
                <span className="rpt-saved-row__title">{report.name}</span>
                {report.is_default && <SavedReportDefaultBadge />}
                <SavedReportVisibilityBadge visibility={report.visibility} />
            </div>
            {report.description && <p className="rpt-saved-row__description">{report.description}</p>}
            <div className="rpt-saved-row__meta">
                <ReportKeyBadge reportKey={report.report_key} />
                {report.category && <span>{report.category}</span>}
                <span>Runs: {report.run_count}</span>
                {report.last_run_at && <span>Last run: {formatDateTime(report.last_run_at)}</span>}
            </div>
        </div>
        <div className="rpt-saved-row__actions">
            {onRun && <SavedReportRunButton onClick={() => onRun(report)} loading={runLoading} variant="primary" label="Run" />}
            {onEdit && (
                <button type="button" className="rpt-icon-btn" onClick={() => onEdit(report)} aria-label="Edit saved report">
                    <Pencil size={16} />
                </button>
            )}
            {onShare && report.visibility === "private" && (
                <button type="button" className="rpt-icon-btn" onClick={() => onShare(report)} aria-label="Share saved report">
                    <Share2 size={16} />
                </button>
            )}
            {onUnshare && report.visibility !== "private" && (
                <button type="button" className="rpt-icon-btn" onClick={() => onUnshare(report)} aria-label="Make private">
                    <Users size={16} />
                </button>
            )}
            {onSetDefault && !report.is_default && (
                <button type="button" className="rpt-icon-btn" onClick={() => onSetDefault(report)} aria-label="Set as default">
                    <Star size={16} />
                </button>
            )}
            {onDelete && (
                <button type="button" className="rpt-icon-btn rpt-icon-btn--danger" onClick={() => onDelete(report)} aria-label="Delete saved report">
                    <Trash2 size={16} />
                </button>
            )}
        </div>
    </div>
);

export default SavedReportRow;