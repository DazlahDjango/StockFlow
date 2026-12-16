// frontend/src/components/reporting/dashboard/StockByLocationPanel.tsx

import ReportPanel from "../common/ReportPanel";
import StockByLocationMap from "./StockByLocationMap";
import { Warehouse } from "lucide-react";
import { formatNumber, formatPercent } from "@/utils/reporting";
import type { StockByLocationData } from "@/types/reporting";

export interface StockByLocationPanelProps {
    data: StockByLocationData | null;
    loading?: boolean;
    error?: string | null;
    onRetry?: () => void;
    showMap?: boolean;
    onRowClick?: (warehouseId: string) => void;
    className?: string;
}

const StockByLocationPanel = ({ data, loading = false, error = null, onRetry, showMap = true, onRowClick, className = "" }: StockByLocationPanelProps) => {
    const rows = data?.rows ?? [];
    return (
        <ReportPanel
            title="Stock by location"
            subtitle="Where your stock is held"
            loading={loading}
            error={error}
            onRetry={onRetry}
            empty={rows.length === 0 && !loading}
            emptyMessage="No stock balances to show."
            className={`rpt-dashboard-panel ${className}`.trim()}
        >
            <div className="rpt-stock-by-location">
                {showMap && <StockByLocationMap warehouses={rows.map((r) => ({ id: r.warehouse_id ?? "", name: r.warehouse_name, share: r.share_pct }))} />}
                <ul className="rpt-stock-by-location__list">
                    {rows.map((row) => {
                        const Tag = onRowClick ? "button" : "li";
                        return (
                            <Tag
                                key={row.warehouse_id ?? row.warehouse_name}
                                type={onRowClick ? "button" : undefined}
                                className={`rpt-stock-by-location__row ${onRowClick ? "rpt-stock-by-location__row--clickable" : ""}`.trim()}
                                onClick={onRowClick && row.warehouse_id ? () => onRowClick(row.warehouse_id as string) : undefined}
                            >
                                <span className="rpt-stock-by-location__icon"><Warehouse size={14} /></span>
                                <span className="rpt-stock-by-location__name">{row.warehouse_name || "Unnamed warehouse"}</span>
                                <span className="rpt-stock-by-location__qty">{formatNumber(row.total_on_hand)}</span>
                                <span className="rpt-stock-by-location__share">{formatPercent(row.share_pct)}</span>
                            </Tag>
                        );
                    })}
                </ul>
            </div>
        </ReportPanel>
    );
};

export default StockByLocationPanel;