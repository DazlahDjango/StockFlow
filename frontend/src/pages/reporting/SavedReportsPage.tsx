// frontend/src/pages/reporting/SavedReportsPage.tsx

import { useCallback, useState } from "react";
import { useNavigate } from "react-router-dom";
import { useTenantSlug } from "@/hooks/tenants";
import { SavedReportList, SavedReportCreateDialog } from "@/components/reporting/savedReports";
import { ReportHeader } from "@/components/reporting/common";
import type { SavedReport } from "@/types/reporting";

const SavedReportsPage = () => {
    const slug = useTenantSlug() ?? "";
    const navigate = useNavigate();
    const [createOpen, setCreateOpen] = useState(false);

    const handleBack = useCallback(() => navigate("/reporting/dashboard"), [navigate]);
    const handleCreate = useCallback(() => setCreateOpen(true), []);
    const handleClose = useCallback(() => setCreateOpen(false), []);
    const handleCreated = useCallback((report: SavedReport) => {
        navigate(`/reporting/saved-reports/${report.id}`);
    }, [navigate]);

    return (
        <div className="rpt-saved-reports-page">
            <ReportHeader
                title="Saved reports"
                subtitle="Presets you and your team can re-run quickly"
                actions={
                    <div className="rpt-saved-reports-page__actions">
                        <button type="button" className="rpt-btn rpt-btn--ghost rpt-btn--sm" onClick={handleBack}>
                            Back to dashboard
                        </button>
                    </div>
                }
            />
            <SavedReportList
                slug={slug}
                onCreate={handleCreate}
                onRun={(report) => navigate(`/reporting/saved-reports/${report.id}`)}
            />
            <SavedReportCreateDialog
                open={createOpen}
                slug={slug}
                onCreated={handleCreated}
                onClose={handleClose}
            />
        </div>
    );
};

export default SavedReportsPage;