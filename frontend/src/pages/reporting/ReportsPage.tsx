// frontend/src/pages/reporting/ReportsPage.tsx

import { useCallback, useMemo } from "react";
import { useNavigate, useSearchParams } from "react-router-dom";
import { useTenantSlug } from "@/hooks/tenants";
import { useReportingContext } from "@/contexts/reporting";
import { ReportPicker, ReportRunner } from "@/components/reporting/reports";
import { ReportScopeBar } from "@/components/reporting/common";
import { useWarehouses } from "@/hooks/warehouse/useWarehouses";
import { reportingPaths } from "@/constants/routes/reporting";

const ReportsPage = () => {
    const slug = useTenantSlug() ?? "";
    const navigate = useNavigate();
    const [searchParams, setSearchParams] = useSearchParams();
    const { reportDefinitions } = useReportingContext();
    const { items: warehouses = [] } = useWarehouses(slug);
    const selectedKey = searchParams.get("report_key") ?? "";

    const handleSelect = useCallback(
        (key: string) => {
            const next = new URLSearchParams(searchParams);
            next.set("report_key", key);
            setSearchParams(next, { replace: true });
        },
        [searchParams, setSearchParams]
    );

    const handleBack = useCallback(() => {
        navigate(reportingPaths.dashboard(slug));
    }, [navigate, slug]);

    const selected = useMemo(
        () => reportDefinitions.find((entry) => entry.key === selectedKey) ?? null,
        [reportDefinitions, selectedKey]
    );

    const params = useMemo(() => {
        const raw: Record<string, unknown> = {};
        searchParams.forEach((value, key) => {
            if (key === "report_key") return;
            raw[key] = value;
        });
        return raw;
    }, [searchParams]);

    return (
        <div className="rpt-reports-page">
            <div className="rpt-reports-page__header">
                <h1 className="rpt-reports-page__title">Reports</h1>
                <button type="button" className="rpt-btn rpt-btn--ghost rpt-btn--sm" onClick={handleBack}>
                    Back to dashboard
                </button>
            </div>
            <ReportScopeBar warehouses={warehouses} />
            {selectedKey ? (
                <div className="rpt-reports-page__runner">
                    <ReportRunner slug={slug} reportKey={selectedKey} params={params} />
                </div>
            ) : (
                <ReportPicker onSelect={handleSelect} />
            )}
            {selected && (
                <p className="rpt-reports-page__meta">
                    Viewing: {selected.label} ({selected.category})
                </p>
            )}
        </div>
    );
};

export default ReportsPage;