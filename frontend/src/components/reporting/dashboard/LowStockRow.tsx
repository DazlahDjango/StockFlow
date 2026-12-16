// frontend/src/components/reporting/dashboard/LowStockRow.tsx

import { Package } from "lucide-react";
import { formatQuantity } from "@/utils/reporting";
import type { LowStockRow as LowStockRowType } from "@/types/reporting";

export interface LowStockRowProps {
    row: LowStockRowType;
    onClick?: () => void;
    className?: string;
}

const LowStockRow = ({ row, onClick, className = "" }: LowStockRowProps) => {
    const Tag = onClick ? "button" : "div";
    return (
        <Tag
            type={onClick ? "button" : undefined}
            className={`rpt-low-stock-row ${onClick ? "rpt-low-stock-row--clickable" : ""} ${className}`.trim()}
            onClick={onClick}
        >
            <span className="rpt-low-stock-row__thumb"><Package size={14} /></span>
            <div className="rpt-low-stock-row__main">
                <span className="rpt-low-stock-row__name">{row.product_name || "Unnamed product"}</span>
                <span className="rpt-low-stock-row__meta">
                    {row.sku && <span>SKU {row.sku}</span>}
                    {row.warehouse_name && <span>{row.warehouse_name}</span>}
                </span>
            </div>
            <div className="rpt-low-stock-row__qty">
                <span className="rpt-low-stock-row__current">{formatQuantity(row.current_quantity)}</span>
                <span className="rpt-low-stock-row__threshold">≤ {formatQuantity(row.reorder_threshold)}</span>
            </div>
        </Tag>
    );
};

export default LowStockRow;