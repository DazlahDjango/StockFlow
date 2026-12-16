// frontend/src/components/reporting/reports/ReportRunnerHeader.tsx

import ReportKeyBadge from "./ReportKeyBadge";
import ReportRefreshButton from "../common/ReportRefreshButton";
import CopyReportLinkButton from "../common/CopyReportLinkButton";
import ExportButton from "../common/ExportButton";
import SourceBadge from "../common/SourceBadge";

export interface ReportRunnerHeaderProps {
    slug: string;
    reportKey: string;
    label?: string;
    category?: string;
    warehouseScope?: boolean;
    source?: string;
    loading?: boolean;
    onRefresh?: () => void;
    params?: Record<string, unknown>;
    className?: string;
}

const ReportRunnerHeader = ({ slug, reportKey, label, category, warehouseScope, source, loading = false, onRefresh, params, className = "" }: ReportRunnerHeaderProps) => (
    <header className={`rpt-runner-header ${className}`.trim()}>
        <div className="rpt-runner-header__left">
            <h2 className="rpt-runner-header__title">{label ?? reportKey}</h2>
            <div className="rpt-runner-header__meta">
                <ReportKeyBadge reportKey={reportKey} />
                {category && <span className="rpt-runner-header__category">{category}</span>}
                {warehouseScope && <span className="rpt-runner-header__tag">Warehouse-scoped</span>}
                {source && <SourceBadge source={source} />}
            </div>
        </div>
        <div className="rpt-runner-header__actions">
            {onRefresh && <ReportRefreshButton onClick={onRefresh} loading={loading} />}
            <CopyReportLinkButton reportKey={reportKey} params={params} />
            <ExportButton slug={slug} reportKey={reportKey} params={params} />
        </div>
    </header>
);

export default ReportRunnerHeader;