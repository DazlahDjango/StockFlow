// frontend/src/components/reporting/dashboard/WarehouseUtilizationRow.tsx

import { Warehouse, MapPin } from "lucide-react";
import { formatPercent } from "@/utils/reporting";
import type { WarehouseUtilizationRow as WarehouseUtilizationRowType } from "@/types/reporting";

export interface WarehouseUtilizationRowProps {
    row: WarehouseUtilizationRowType;
    onClick?: () => void;
    className?: string;
}

const WarehouseUtilizationRow = ({ row, onClick, className = "" }: WarehouseUtilizationRowProps) => {
    const Tag = onClick ? "button" : "div";
    const pct = row.utilization_pct ?? 0;
    const tone = pct >= 90 ? "danger" : pct >= 75 ? "warning" : "success";
    return (
        <Tag
            type={onClick ? "button" : undefined}
            className={`rpt-util-row rpt-util-row--${tone} ${onClick ? "rpt-util-row--clickable" : ""} ${className}`.trim()}
            onClick={onClick}
        >
            <span className="rpt-util-row__icon">
                {row.scope === "location" ? <MapPin size={14} /> : <Warehouse size={14} />}
            </span>
            <div className="rpt-util-row__main">
                <span className="rpt-util-row__name">
                    {row.scope === "location" ? `Location ${row.location_id ?? ""}` : `Warehouse ${row.warehouse_id}`}
                </span>
                <span className="rpt-util-row__meta">
                    {row.used.toFixed(0)} / {row.capacity.toFixed(0)} {row.unit}
                </span>
            </div>
            <span className="rpt-util-row__pct">{row.utilization_pct === null ? "—" : formatPercent(pct)}</span>
        </Tag>
    );
};

export default WarehouseUtilizationRow;