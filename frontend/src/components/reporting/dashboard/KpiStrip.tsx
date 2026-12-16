// frontend/src/components/reporting/dashboard/KpiStrip.tsx

import KpiCard from "../common/KpiCard";
import { DollarSign, Package, Boxes, TriangleAlert, ShoppingCart, PackageX } from "lucide-react";
import { kpiCards } from "@/utils/reporting";
import type { KpiData } from "@/types/reporting";
export interface KpiStripProps {
    data: KpiData | null;
    loading?: boolean;
    onCardClick?: (key: string) => void;
    className?: string;
}

const ICONS: Record<string, React.ReactNode> = {
    "Inventory value": <DollarSign size={16} />,
    "Products": <Package size={16} />,
    "Stock units": <Boxes size={16} />,
    "Low stock": <TriangleAlert size={16} />,
    "Pending POs": <ShoppingCart size={16} />,
    "Stockouts": <PackageX size={16} />,
};

const TONES: Record<string, "neutral" | "positive" | "negative" | "warning"> = {
    "Inventory value": "neutral",
    "Products": "neutral",
    "Stock units": "neutral",
    "Low stock": "warning",
    "Pending POs": "warning",
    "Stockouts": "negative",
};

const KpiStrip = ({ data, loading = false, onCardClick, className = "" }: KpiStripProps) => {
    const cards = data ? kpiCards(data) : [];
    return (
        <div className={`rpt-kpi-strip ${className}`.trim()}>
            {loading && !data ? (
                Array.from({ length: 6 }).map((_, index) => (
                    <KpiCard key={index} label="" value="" loading />
                ))
            ) : cards.length > 0 ? (
                cards.map((card) => (
                    <KpiCard
                        key={card.label}
                        label={card.label}
                        value={card.value}
                        hint={card.hint}
                        tone={TONES[card.label] ?? card.tone}
                        icon={ICONS[card.label]}
                        loading={loading}
                        onClick={onCardClick ? () => onCardClick(card.label) : undefined}
                    />
                ))
            ) : (
                <p className="rpt-kpi-strip__empty">No KPI data available.</p>
            )}
        </div>
    );
};

export default KpiStrip;