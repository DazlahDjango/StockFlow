// frontend/src/components/reporting/dashboard/TopMovingRow.tsx

import { Package } from "lucide-react";
import { formatNumber, formatQuantity } from "@/utils/reporting";
import type { TopMovingRow as TopMovingRowType } from "@/types/reporting";

export interface TopMovingRowProps {
    row: TopMovingRowType;
    onClick?: () => void;
    className?: string;
}

const TopMovingRow = ({ row, onClick, className = "" }: TopMovingRowProps) => {
    const Tag = onClick ? "button" : "div";
    return (
        <Tag
            type={onClick ? "button" : undefined}
            className={`rpt-top-moving-row ${onClick ? "rpt-top-moving-row--clickable" : ""} ${className}`.trim()}
            onClick={onClick}
        >
            <span className="rpt-top-moving-row__rank">{row.rank}</span>
            <span className="rpt-top-moving-row__thumb"><Package size={14} /></span>
            <div className="rpt-top-moving-row__main">
                <span className="rpt-top-moving-row__name">{row.product_name || "Unnamed product"}</span>
                {row.sku && <span className="rpt-top-moving-row__meta">SKU {row.sku}</span>}
            </div>
            <div className="rpt-top-moving-row__qty">
                <span className="rpt-top-moving-row__units">{formatQuantity(row.units_moved)}</span>
                <span className="rpt-top-moving-row__count">{formatNumber(row.movement_count)} moves</span>
            </div>
        </Tag>
    );
};

export default TopMovingRow;