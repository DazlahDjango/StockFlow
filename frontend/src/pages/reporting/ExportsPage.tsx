// frontend/src/pages/reporting/ExportsPage.tsx

import { useCallback, useState } from "react";
import { useNavigate } from "react-router-dom";
import { useTenantSlug } from "@/hooks/tenants";
import { ExportJobList, ExportDialog } from "@/components/reporting/exports";
import { ReportHeader } from "@/components/reporting/common";

const ExportsPage = () => {
    const slug = useTenantSlug() ?? "";
    const navigate = useNavigate();
    const [dialogOpen, setDialogOpen] = useState(false);

    const handleBack = useCallback(() => navigate("/reporting/dashboard"), [navigate]);
    const handleCreate = useCallback(() => setDialogOpen(true), []);
    const handleCloseDialog = useCallback(() => setDialogOpen(false), []);

    return (
        <div className="rpt-exports-page">
            <ReportHeader
                title="Exports"
                subtitle="Download or manage generated report exports"
                actions={
                    <div className="rpt-exports-page__actions">
                        <button type="button" className="rpt-btn rpt-btn--ghost rpt-btn--sm" onClick={handleBack}>
                            Back to dashboard
                        </button>
                    </div>
                }
            />
            <ExportJobList slug={slug} onCreate={handleCreate} />
            <ExportDialog
                open={dialogOpen}
                slug={slug}
                reportKey="accounts.users.summary"
                onClose={handleCloseDialog}
            />
        </div>
    );
};

export default ExportsPage;