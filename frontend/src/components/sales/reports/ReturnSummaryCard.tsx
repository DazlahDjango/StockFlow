// frontend/src/components/sales/reports/ReturnSummaryCard.tsx

import { MoneyText, SalesLoadingIndicator } from "../common";
import type { ReturnSummary } from "@/types/sales";

interface ReturnSummaryCardProps {
    data: ReturnSummary | null;
    isLoading?: boolean;
}

export const ReturnSummaryCard = ({ data, isLoading }: ReturnSummaryCardProps) => {
    if (isLoading) return <div className="sls-card sls-p-4"><SalesLoadingIndicator /></div>;
    if (!data) return null;

    return (
        <div className="sls-card sls-report-card">
            <h3 className="sls-card-title">Return Summary</h3>
            <div className="sls-stat-grid">
                <div className="sls-stat"><span className="sls-stat-label">Total</span><span className="sls-stat-value">{data.total}</span></div>
                <div className="sls-stat"><span className="sls-stat-label">Restocked</span><span className="sls-stat-value sls-text-success">{data.restocked}</span></div>
                <div className="sls-stat"><span className="sls-stat-label">Written Off</span><span className="sls-stat-value sls-text-danger">{data.written_off}</span></div>
                <div className="sls-stat"><span className="sls-stat-label">Total Refund</span><MoneyText value={data.total_refund} className="sls-stat-value" /></div>
            </div>
        </div>
    );
};

export default ReturnSummaryCard;