// frontend/src/components/reporting/detail/MovementHistorySummaryCards.tsx

import StatTile from "../common/StatTile";
import { ArrowDownToLine, ArrowUpFromLine, Minus } from "lucide-react";
import { formatNumber, formatQuantity } from "@/utils/reporting";

export interface MovementHistorySummaryCardsProps {
    summary: Record<string, unknown> | null;
    loading?: boolean;
    className?: string;
}

const MovementHistorySummaryCards = ({ summary, loading = false, className = "" }: MovementHistorySummaryCardsProps) => {
    const total = summary ? Number(summary["total"] ?? 0) : 0;
    const inboundCount = summary ? Number(summary["inbound_count"] ?? 0) : 0;
    const outboundCount = summary ? Number(summary["outbound_count"] ?? 0) : 0;
    const neutralCount = summary ? Number(summary["neutral_count"] ?? 0) : 0;
    const inboundQty = summary ? String(summary["inbound_quantity"] ?? "0") : "0";
    const outboundQty = summary ? String(summary["outbound_quantity"] ?? "0") : "0";
    return (
        <div className={`rpt-movement-summary ${className}`.trim()}>
            <StatTile label="Total movements" value={loading ? "…" : formatNumber(total)} tone="neutral" />
            <StatTile label="Inbound" value={loading ? "…" : `${formatNumber(inboundCount)} (${formatQuantity(inboundQty)})`} tone="positive" icon={<ArrowDownToLine size={14} />} />
            <StatTile label="Outbound" value={loading ? "…" : `${formatNumber(outboundCount)} (${formatQuantity(outboundQty)})`} tone="warning" icon={<ArrowUpFromLine size={14} />} />
            <StatTile label="Neutral" value={loading ? "…" : formatNumber(neutralCount)} tone="neutral" icon={<Minus size={14} />} />
        </div>
    );
};

export default MovementHistorySummaryCards;