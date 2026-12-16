// frontend/src/components/reporting/savedReports/SavedReportList.tsx

import { useState } from "react";
import { Plus, RefreshCw, List, LayoutGrid } from "lucide-react";
import SavedReportRow from "./SavedReportRow";
import SavedReportCard from "./SavedReportCard";
import SavedReportEmptyState from "./SavedReportEmptyState";
import SavedReportSkeleton from "./SavedReportSkeleton";
import SavedReportDeleteDialog from "./SavedReportDeleteDialog";
import SavedReportShareDialog from "./SavedReportShareDialog";
import SavedReportUnshareDialog from "./SavedReportUnshareDialog";
import ReportErrorState from "../common/ReportErrorState";
import { useSavedReports } from "@/hooks/reporting/useSavedReports";
import type { SavedReport } from "@/types/reporting";

export interface SavedReportListProps {
    slug: string;
    view?: "list" | "grid";
    autoLoad?: boolean;
    onCreate?: () => void;
    onEdit?: (report: SavedReport) => void;
    onRun?: (report: SavedReport) => void;
    className?: string;
}

const SavedReportList = ({ slug, view = "list", autoLoad = true, onCreate, onEdit, onRun, className = "" }: SavedReportListProps) => {
    const { list, listLoading, listError, listEmpty, load, run, share, unshare, setDefault, remove, runLoading, shareLoading, deleteLoading } = useSavedReports({ slug });
    const [localView, setLocalView] = useState<"list" | "grid">(view);
    const [shareTarget, setShareTarget] = useState<SavedReport | null>(null);
    const [unshareTarget, setUnshareTarget] = useState<SavedReport | null>(null);
    const [deleteTarget, setDeleteTarget] = useState<SavedReport | null>(null);

    if (listLoading && list.length === 0) return <SavedReportSkeleton className={className} />;
    if (listError && list.length === 0) return <ReportErrorState message={listError} onRetry={() => load()} className={className} />;
    if (listEmpty) return <SavedReportEmptyState onCreate={onCreate} className={className} />;

    const handleRun = async (report: SavedReport) => {
        if (onRun) return onRun(report);
        try {
            await run(report.id);
        } catch {
            return;
        }
    };

    return (
        <div className={`rpt-saved-list ${className}`.trim()}>
            <div className="rpt-saved-list__toolbar">
                <div className="rpt-saved-list__view-toggle">
                    <button type="button" className={`rpt-icon-btn ${localView === "list" ? "rpt-icon-btn--active" : ""}`.trim()} onClick={() => setLocalView("list")} aria-label="List view">
                        <List size={16} />
                    </button>
                    <button type="button" className={`rpt-icon-btn ${localView === "grid" ? "rpt-icon-btn--active" : ""}`.trim()} onClick={() => setLocalView("grid")} aria-label="Grid view">
                        <LayoutGrid size={16} />
                    </button>
                </div>
                <div className="rpt-saved-list__actions">
                    <button type="button" className="rpt-btn rpt-btn--ghost rpt-btn--sm" onClick={() => load()}>
                        <RefreshCw size={14} />
                        <span>Refresh</span>
                    </button>
                    {onCreate && (
                        <button type="button" className="rpt-btn rpt-btn--primary rpt-btn--sm" onClick={onCreate}>
                            <Plus size={14} />
                            <span>New saved report</span>
                        </button>
                    )}
                </div>
            </div>
            {localView === "list" ? (
                <div className="rpt-saved-list__items">
                    {list.map((report) => (
                        <SavedReportRow
                            key={report.id}
                            report={report}
                            onRun={handleRun}
                            onEdit={onEdit ? () => onEdit(report) : undefined}
                            onShare={(r) => setShareTarget(r)}
                            onUnshare={(r) => setUnshareTarget(r)}
                            onSetDefault={(r) => setDefault(r.id)}
                            onDelete={(r) => setDeleteTarget(r)}
                            runLoading={runLoading}
                        />
                    ))}
                </div>
            ) : (
                <div className="rpt-saved-list__grid">
                    {list.map((report) => (
                        <SavedReportCard
                            key={report.id}
                            report={report}
                            onRun={handleRun}
                            onEdit={onEdit ? () => onEdit(report) : undefined}
                            onShare={(r) => setShareTarget(r)}
                            onUnshare={(r) => setUnshareTarget(r)}
                            onSetDefault={(r) => setDefault(r.id)}
                            onDelete={(r) => setDeleteTarget(r)}
                            runLoading={runLoading}
                        />
                    ))}
                </div>
            )}
            <SavedReportShareDialog
                open={Boolean(shareTarget)}
                slug={slug}
                report={shareTarget}
                loading={shareLoading}
                onConfirm={async (roles) => { if (shareTarget) { await share(shareTarget.id, { roles }); setShareTarget(null); } }}
                onCancel={() => setShareTarget(null)}
            />
            <SavedReportUnshareDialog
                open={Boolean(unshareTarget)}
                report={unshareTarget}
                loading={shareLoading}
                onConfirm={async () => { if (unshareTarget) { await unshare(unshareTarget.id); setUnshareTarget(null); } }}
                onCancel={() => setUnshareTarget(null)}
            />
            <SavedReportDeleteDialog
                open={Boolean(deleteTarget)}
                report={deleteTarget}
                loading={deleteLoading}
                onConfirm={async () => { if (deleteTarget) { await remove(deleteTarget.id); setDeleteTarget(null); } }}
                onCancel={() => setDeleteTarget(null)}
            />
        </div>
    );
};

export default SavedReportList;