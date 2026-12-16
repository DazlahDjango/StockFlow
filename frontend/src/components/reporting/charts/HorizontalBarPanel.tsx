// frontend/src/components/reporting/charts/HorizontalBarPanel.tsx

import { Bar, BarChart, CartesianGrid, Cell, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import ChartTooltip from "./ChartTooltip";
import ChartEmptyState from "./ChartEmptyState";
import ChartLoadingState from "./ChartLoadingState";
import { formatNumber } from "@/utils/reporting";

export interface HorizontalBarItem {
    key: string;
    label: string;
    value: number;
    color?: string;
}

export interface HorizontalBarPanelProps {
    items: HorizontalBarItem[];
    height?: number;
    loading?: boolean;
    emptyMessage?: string;
    className?: string;
    valueFormatter?: (value: number) => string;
    onBarClick?: (item: HorizontalBarItem) => void;
}

const HorizontalBarPanel = ({ items, height, loading = false, emptyMessage, className = "", valueFormatter, onBarClick }: HorizontalBarPanelProps) => {
    if (loading) return <ChartLoadingState height={height ?? 220} className={className} />;
    if (!items || items.length === 0) return <ChartEmptyState message={emptyMessage} height={height ?? 220} className={className} />;
    const computedHeight = height ?? Math.max(160, items.length * 32 + 24);
    const format = (value: number) => (valueFormatter ? valueFormatter(value) : formatNumber(value));

    return (
        <div className={`rpt-chart-panel rpt-horizontal-bar ${className}`.trim()} style={{ width: "100%", height: computedHeight }}>
            <ResponsiveContainer width="100%" height="100%">
                <BarChart data={items} layout="vertical" margin={{ top: 4, right: 16, bottom: 4, left: 8 }}>
                    <CartesianGrid stroke="var(--sf-border)" strokeDasharray="3 3" horizontal={false} />
                    <XAxis type="number" tickFormatter={format} tick={{ fill: "var(--sf-text-muted)", fontSize: 11 }} axisLine={false} tickLine={false} />
                    <YAxis type="category" dataKey="label" width={120} tick={{ fill: "var(--sf-text-secondary)", fontSize: 12 }} axisLine={false} tickLine={false} />
                    <Tooltip content={<ChartTooltip valueFormatter={(value) => format(Number(value))} />} cursor={{ fill: "var(--sf-surface-hover)" }} />
                    <Bar
                        dataKey="value"
                        radius={[0, 4, 4, 0]}
                        onClick={onBarClick ? (entry) => { const item = entry?.payload as HorizontalBarItem | undefined; if (item) onBarClick(item); } : undefined}
                    >
                        {items.map((item) => (
                            <Cell key={item.key} fill={item.color ?? "var(--sf-primary)"} />
                        ))}
                    </Bar>
                </BarChart>
            </ResponsiveContainer>
        </div>
    );
};

export default HorizontalBarPanel;