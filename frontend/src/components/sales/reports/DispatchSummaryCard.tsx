// frontend/src/components/sales/reports/DispatchSummaryCard.tsx

import { SalesLoadingIndicator } from "../common";
import type { DispatchSummary } from "@/types/sales";

interface DispatchSummaryCardProps {
    data: DispatchSummary | null;
    isLoading?: boolean;
}

export const DispatchSummaryCard = ({ data, isLoading }: DispatchSummaryCardProps) => {
    if (isLoading) return <div className="sls-card sls-p-4"><SalesLoadingIndicator /></div>;
    if (!data) return null;

    return (
        <div className="sls-card sls-report-card">
            <h3 className="sls-card-title">Dispatch Summary</h3>
            <div className="sls-stat-grid">
                <div className="sls-stat"><span className="sls-stat-label">Total</span><span className="sls-stat-value">{data.total}</span></div>
                <div className="sls-stat"><span className="sls-stat-label">Delivered</span><span className="sls-stat-value sls-text-success">{data.delivered}</span></div>
                <div className="sls-stat"><span className="sls-stat-label">In Transit</span><span className="sls-stat-value sls-text-info">{data.in_transit}</span></div>
                <div className="sls-stat"><span className="sls-stat-label">Failed</span><span className="sls-stat-value sls-text-danger">{data.failed}</span></div>
            </div>
        </div>
    );
};

export default DispatchSummaryCard;