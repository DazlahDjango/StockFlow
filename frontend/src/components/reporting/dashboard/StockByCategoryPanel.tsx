// frontend/src/components/reporting/dashboard/StockByCategoryPanel.tsx

import { useMemo } from "react";
import ReportPanel from "../common/ReportPanel";
import DonutChartPanel from "../charts/DonutChartPanel";
import { toCategoryDonut } from "@/utils/reporting";
import type { StockByCategoryData } from "@/types/reporting";

export interface StockByCategoryPanelProps {
    data: StockByCategoryData | null;
    loading?: boolean;
    error?: string | null;
    onRetry?: () => void;
    onCategoryClick?: (categoryId: string | null) => void;
    className?: string;
}

const StockByCategoryPanel = ({ data, loading = false, error = null, onRetry, onCategoryClick, className = "" }: StockByCategoryPanelProps) => {
    const slices = useMemo(() => (data ? toCategoryDonut(data.rows, data.total) : []), [data]);
    return (
        <ReportPanel
            title="Stock by category"
            subtitle="Distribution of stock across product categories"
            loading={loading}
            error={error}
            onRetry={onRetry}
            empty={slices.length === 0 && !loading}
            emptyMessage="No category distribution available."
            className={`rpt-dashboard-panel ${className}`.trim()}
        >
            <DonutChartPanel
                slices={slices}
                centerLabel="Total units"
                centerValue={data?.total ? formatTotal(data.total) : undefined}
                height={200}
                onSliceClick={onCategoryClick ? (slice) => onCategoryClick(slice.key === "uncategorized" ? null : slice.key) : undefined}
            />
        </ReportPanel>
    );
};

const formatTotal = (raw: string): string => {
    const n = Number(raw);
    if (!Number.isFinite(n)) return raw;
    return new Intl.NumberFormat().format(n);
};

export default StockByCategoryPanel;