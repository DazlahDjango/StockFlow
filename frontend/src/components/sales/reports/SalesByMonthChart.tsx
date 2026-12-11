// frontend/src/components/sales/reports/SalesByMonthChart.tsx

import { MoneyText, SalesLoadingIndicator } from "../common";
import type { SalesByMonthRow } from "@/types/sales";

interface SalesByMonthChartProps {
    data: SalesByMonthRow[] | null;
    isLoading?: boolean;
}

export const SalesByMonthChart = ({ data, isLoading }: SalesByMonthChartProps) => {
    if (isLoading) return <div className="sls-card sls-p-4"><SalesLoadingIndicator /></div>;
    if (!data || data.length === 0) return <div className="sls-card sls-p-4 sls-text-muted">No data available.</div>;

    return (
        <div className="sls-card sls-report-card">
            <h3 className="sls-card-title">Sales by Month</h3>
            <div className="sls-chart-list">
                {data.map((row) => (
                    <div key={row.month} className="sls-chart-row">
                        <span className="sls-chart-label">{new Date(row.month).toLocaleString("default", { month: "short", year: "numeric" })}</span>
                        <div className="sls-chart-bar-track">
                            <div className="sls-chart-bar-fill" style={{ width: `${Math.min((parseFloat(row.total_amount) / 50000) * 100, 100)}%` }} />
                        </div>
                        <MoneyText value={row.total_amount} className="sls-chart-value" />
                    </div>
                ))}
            </div>
        </div>
    );
};

export default SalesByMonthChart;