// frontend/src/components/reporting/detail/MovementHistoryRow.tsx

import { ArrowDownToLine, ArrowUpFromLine, Minus, ArrowLeftRight } from "lucide-react";
import { formatDateTime, formatQuantity } from "@/utils/reporting";
import type { MovementHistoryRow as MovementHistoryRowType } from "@/types/reporting";

export interface MovementHistoryRowProps {
    row: MovementHistoryRowType;
    onClick?: () => void;
    className?: string;
}

const MovementHistoryRow = ({ row, onClick, className = "" }: MovementHistoryRowProps) => {
    const direction = row.direction || "neutral";
    const icon = direction === "in" ? <ArrowDownToLine size={14} /> : direction === "out" ? <ArrowUpFromLine size={14} /> : row.movement_type?.includes("transfer") ? <ArrowLeftRight size={14} /> : <Minus size={14} />;
    const Tag = onClick ? "tr" : "tr";
    return (
        <Tag className={`rpt-movement-row rpt-movement-row--${direction} ${onClick ? "rpt-movement-row--clickable" : ""} ${className}`.trim()} onClick={onClick}>
            <td className="rpt-movement-row__icon">{icon}</td>
            <td className="rpt-movement-row__type">{row.movement_type || "—"}</td>
            <td className="rpt-movement-row__product">{row.product_id}</td>
            <td className="rpt-movement-row__warehouse">{row.warehouse_id}</td>
            <td className="rpt-movement-row__qty">{formatQuantity(row.quantity)}</td>
            <td className="rpt-movement-row__reference">{row.reference_type || "—"}</td>
            <td className="rpt-movement-row__date">{formatDateTime(row.occurred_at)}</td>
        </Tag>
    );
};

export default MovementHistoryRow;