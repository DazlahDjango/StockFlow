// frontend/src/components/sales/reports/SalesSummaryCard.tsx

import { MoneyText, SalesLoadingIndicator } from "../common";
import type { SalesSummary } from "@/types/sales";

interface SalesSummaryCardProps {
    data: SalesSummary | null;
    isLoading?: boolean;
}

export const SalesSummaryCard = ({ data, isLoading }: SalesSummaryCardProps) => {
    if (isLoading) return <div className="sls-card sls-p-4"><SalesLoadingIndicator /></div>;
    if (!data) return null;

    return (
        <div className="sls-card sls-report-card">
            <h3 className="sls-card-title">Sales Summary</h3>
            <div className="sls-stat-grid">
                <div className="sls-stat">
                    <span className="sls-stat-label">Orders</span>
                    <span className="sls-stat-value">{data.order_count}</span>
                </div>
                <div className="sls-stat">
                    <span className="sls-stat-label">Revenue</span>
                    <MoneyText value={data.total_amount} className="sls-stat-value" />
                </div>
                <div className="sls-stat">
                    <span className="sls-stat-label">Discounts</span>
                    <MoneyText value={data.total_discount} className="sls-stat-value" variant="muted" />
                </div>
                <div className="sls-stat">
                    <span className="sls-stat-label">Tax</span>
                    <MoneyText value={data.total_tax} className="sls-stat-value" variant="muted" />
                </div>
            </div>
        </div>
    );
};

export default SalesSummaryCard;