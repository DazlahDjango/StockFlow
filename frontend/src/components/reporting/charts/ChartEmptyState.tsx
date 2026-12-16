// frontend/src/components/reporting/charts/ChartEmptyState.tsx

import { ChartNoAxesCombined } from "lucide-react";

export interface ChartEmptyStateProps {
    message?: string;
    className?: string;
    height?: number;
}

const ChartEmptyState = ({ message = "No chart data available.", className = "", height = 220 }: ChartEmptyStateProps) => (
    <div className={`rpt-chart-empty ${className}`.trim()} style={{ minHeight: height }} role="status">
        <ChartNoAxesCombined size={28} />
        <p className="rpt-chart-empty__message">{message}</p>
    </div>
);

export default ChartEmptyState;