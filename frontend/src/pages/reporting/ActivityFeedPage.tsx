// frontend/src/pages/reporting/ActivityFeedPage.tsx

import { useCallback } from "react";
import { useNavigate } from "react-router-dom";
import { useTenantSlug } from "@/hooks/tenants";
import { ActivityFeedList } from "@/components/reporting/activity";
import { ReportHeader } from "@/components/reporting/common";

const ActivityFeedPage = () => {
    const slug = useTenantSlug() ?? "";
    const navigate = useNavigate();

    const handleBack = useCallback(() => navigate("/reporting/dashboard"), [navigate]);

    return (
        <div className="rpt-activity-page">
            <ReportHeader
                title="Activity feed"
                subtitle="Recent activity from across your workspace"
                actions={
                    <button type="button" className="rpt-btn rpt-btn--ghost rpt-btn--sm" onClick={handleBack}>
                        Back to dashboard
                    </button>
                }
            />
            <ActivityFeedList slug={slug} limit={50} />
        </div>
    );
};

export default ActivityFeedPage;