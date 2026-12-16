// frontend/src/components/reporting/dashboard/StockSummaryPanel.tsx

import ReportPanel from "../common/ReportPanel";
import DeltaBadge from "../common/DeltaBadge";
import { ArrowDownToLine, ArrowUpFromLine, Scale, Wallet } from "lucide-react";
import { formatNumber, formatPercent, stockSummaryDelta } from "@/utils/reporting";
import type { StockSummaryData } from "@/types/reporting";

export interface StockSummaryPanelProps {
    data: StockSummaryData | null;
    loading?: boolean;
    error?: string | null;
    onRetry?: () => void;
    onMetricClick?: (metric: string) => void;
    className?: string;
}

const StockSummaryPanel = ({ data, loading = false, error = null, onRetry, className = "" }: StockSummaryPanelProps) => {
    const delta = data ? stockSummaryDelta(data) : { net: 0, tone: "neutral" as const };
    return (
        <ReportPanel
            title="Stock summary"
            subtitle="Movement and value overview"
            loading={loading}
            error={error}
            onRetry={onRetry}
            className={`rpt-dashboard-panel ${className}`.trim()}
        >
            {data ? (
                <div className="rpt-stock-summary">
                    <div className="rpt-stock-summary__row">
                        <span className="rpt-stock-summary__icon rpt-stock-summary__icon--positive"><ArrowDownToLine size={14} /></span>
                        <div className="rpt-stock-summary__label-group">
                            <span className="rpt-stock-summary__label">Stock in</span>
                            <span className="rpt-stock-summary__hint">Received this period</span>
                        </div>
                        <span className="rpt-stock-summary__value">{formatNumber(data.stock_in)}</span>
                    </div>
                    <div className="rpt-stock-summary__row">
                        <span className="rpt-stock-summary__icon rpt-stock-summary__icon--warning"><ArrowUpFromLine size={14} /></span>
                        <div className="rpt-stock-summary__label-group">
                            <span className="rpt-stock-summary__label">Stock out</span>
                            <span className="rpt-stock-summary__hint">Dispatched or removed</span>
                        </div>
                        <span className="rpt-stock-summary__value">{formatNumber(data.stock_out)}</span>
                    </div>
                    <div className="rpt-stock-summary__row rpt-stock-summary__row--highlight">
                        <span className="rpt-stock-summary__icon"><Scale size={14} /></span>
                        <div className="rpt-stock-summary__label-group">
                            <span className="rpt-stock-summary__label">Net change</span>
                            <span className="rpt-stock-summary__hint">{formatPercent(data.reservation_rate_pct)} reserved</span>
                        </div>
                        <DeltaBadge value={delta.net} direction={delta.tone === "neutral" ? "flat" : delta.tone === "positive" ? "up" : "down"} suffix="" />
                    </div>
                    <div className="rpt-stock-summary__row">
                        <span className="rpt-stock-summary__icon"><Wallet size={14} /></span>
                        <div className="rpt-stock-summary__label-group">
                            <span className="rpt-stock-summary__label">Stock value</span>
                            <span className="rpt-stock-summary__hint">
                                {data.total_stock_value === null ? "Valuation not configured" : "Current valuation"}
                            </span>
                        </div>
                        <span className="rpt-stock-summary__value">
                            {data.total_stock_value === null ? "—" : formatNumber(data.total_stock_value)}
                        </span>
                    </div>
                </div>
            ) : (
                <p className="rpt-stock-summary__empty">No summary available.</p>
            )}
        </ReportPanel>
    );
};

export default StockSummaryPanel;