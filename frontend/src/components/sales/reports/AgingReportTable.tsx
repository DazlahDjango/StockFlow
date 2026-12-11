// frontend/src/components/sales/reports/AgingReportTable.tsx

import { MoneyText } from "../common";
import type { AgingReport } from "@/types/sales";

interface AgingReportTableProps {
    data: AgingReport | null;
    isLoading?: boolean;
}

export const AgingReportTable = ({ data, isLoading }: AgingReportTableProps) => {
    if (isLoading) return <div className="sls-card sls-p-4 sls-text-muted">Loading report...</div>;
    if (!data) return null;

    return (
        <div className="sls-card sls-report-card">
            <h3 className="sls-card-title">Aging Report</h3>
            <div className="sls-aging-grid">
                <div className="sls-aging-col"><span className="sls-stat-label">Current</span><MoneyText value={data.current} variant="positive" /></div>
                <div className="sls-aging-col"><span className="sls-stat-label">30 Days</span><MoneyText value={data["30"]} /></div>
                <div className="sls-aging-col"><span className="sls-stat-label">60 Days</span><MoneyText value={data["60"]} variant="default" /></div>
                <div className="sls-aging-col"><span className="sls-stat-label">90 Days</span><MoneyText value={data["90"]} variant="negative" /></div>
                <div className="sls-aging-col"><span className="sls-stat-label">90+ Days</span><MoneyText value={data["90_plus"]} variant="negative" /></div>
            </div>
        </div>
    );
};

export default AgingReportTable;