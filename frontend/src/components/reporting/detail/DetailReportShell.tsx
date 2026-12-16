// frontend/src/components/reporting/detail/DetailReportShell.tsx

import type { ReactNode } from "react";
import ReportHeader from "../common/ReportHeader";
import ReportErrorBanner from "../common/ReportErrorBanner";
import ReportScopeBar from "../common/ReportScopeBar";
import type { Warehouse } from "@/types/warehouse";

export interface DetailReportShellProps {
    title: string;
    subtitle?: string;
    badge?: ReactNode;
    headerActions?: ReactNode;
    warehouses?: Warehouse[];
    showScopeBar?: boolean;
    showPeriod?: boolean;
    showWarehouse?: boolean;
    showDateRange?: boolean;
    loading?: boolean;
    error?: string | null;
    onRetry?: () => void;
    onDismissError?: () => void;
    filters?: ReactNode;
    footer?: ReactNode;
    children?: ReactNode;
    className?: string;
}

const DetailReportShell = ({ title, subtitle, badge, headerActions, warehouses = [], showScopeBar = true, showPeriod = true, showWarehouse = true, showDateRange = true, error = null, onRetry, onDismissError, filters, footer, children, className = "" }: DetailReportShellProps) => (
    <div className={`rpt-detail-shell ${className}`.trim()}>
        <ReportHeader title={title} subtitle={subtitle} badge={badge} actions={headerActions} />
        {showScopeBar && <ReportScopeBar warehouses={warehouses} showPeriod={showPeriod} showWarehouse={showWarehouse} showDateRange={showDateRange} />}
        {error && <ReportErrorBanner message={error} onRetry={onRetry} onDismiss={onDismissError} />}
        {filters && <div className="rpt-detail-shell__filters">{filters}</div>}
        <div className="rpt-detail-shell__body">{children}</div>
        {footer && <footer className="rpt-detail-shell__footer">{footer}</footer>}
    </div>
);

export default DetailReportShell;