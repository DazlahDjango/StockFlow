// frontend/src/components/reporting/savedReports/SavedReportCard.tsx

import { Pencil, Trash2, Star, Share2, Users } from "lucide-react";
import SavedReportVisibilityBadge from "./SavedReportVisibilityBadge";
import SavedReportDefaultBadge from "./SavedReportDefaultBadge";
import SavedReportRunButton from "./SavedReportRunButton";
import { formatDateTime } from "@/utils/reporting";
import ReportKeyBadge from "../reports/ReportKeyBadge";
import type { SavedReport } from "@/types/reporting";

export interface SavedReportCardProps {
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

const SavedReportCard = ({ report, onRun, onEdit, onShare, onUnshare, onSetDefault, onDelete, runLoading = false, className = "" }: SavedReportCardProps) => (
    <article className={`rpt-saved-card ${className}`.trim()}>
        <header className="rpt-saved-card__header">
            <div className="rpt-saved-card__title-row">
                <h3 className="rpt-saved-card__title">{report.name}</h3>
                {report.is_default && <SavedReportDefaultBadge />}
            </div>
            <SavedReportVisibilityBadge visibility={report.visibility} />
        </header>
        {report.description && <p className="rpt-saved-card__description">{report.description}</p>}
        <div className="rpt-saved-card__meta">
            <ReportKeyBadge reportKey={report.report_key} />
            {report.category && <span className="rpt-saved-card__category">{report.category}</span>}
        </div>
        <dl className="rpt-detail-list rpt-saved-card__stats">
            <div className="rpt-detail-list__row">
                <dt className="rpt-detail-list__label">Runs</dt>
                <dd className="rpt-detail-list__value">{report.run_count}</dd>
            </div>
            {report.last_run_at && (
                <div className="rpt-detail-list__row">
                    <dt className="rpt-detail-list__label">Last run</dt>
                    <dd className="rpt-detail-list__value">{formatDateTime(report.last_run_at)}</dd>
                </div>
            )}
        </dl>
        <footer className="rpt-saved-card__footer">
            {onRun && <SavedReportRunButton onClick={() => onRun(report)} loading={runLoading} variant="primary" />}
            <div className="rpt-saved-card__icon-actions">
                {onEdit && (
                    <button type="button" className="rpt-icon-btn" onClick={() => onEdit(report)} aria-label="Edit">
                        <Pencil size={16} />
                    </button>
                )}
                {onShare && report.visibility === "private" && (
                    <button type="button" className="rpt-icon-btn" onClick={() => onShare(report)} aria-label="Share">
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
                    <button type="button" className="rpt-icon-btn rpt-icon-btn--danger" onClick={() => onDelete(report)} aria-label="Delete">
                        <Trash2 size={16} />
                    </button>
                )}
            </div>
        </footer>
    </article>
);

export default SavedReportCard;