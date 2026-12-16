// frontend/src/components/reporting/charts/DonutChartPanel.tsx

import { Cell, Pie, PieChart, ResponsiveContainer, Tooltip } from "recharts";
import ChartTooltip from "./ChartTooltip";
import ChartLegend from "./ChartLegend";
import ChartEmptyState from "./ChartEmptyState";
import ChartLoadingState from "./ChartLoadingState";
import type { ChartLegendItem } from "./ChartLegend";
import { formatNumber } from "@/utils/reporting";

export interface DonutSlice {
    key: string;
    label: string;
    value: number;
    pct?: number;
    color?: string;
}

export interface DonutChartPanelProps {
    slices: DonutSlice[];
    centerLabel?: string;
    centerValue?: string;
    height?: number;
    loading?: boolean;
    emptyMessage?: string;
    className?: string;
    onSliceClick?: (slice: DonutSlice) => void;
    legendOrientation?: "horizontal" | "vertical";
    showLegend?: boolean;
    valueFormatter?: (value: number) => string;
}

const DEFAULT_COLORS = ["var(--sf-primary)", "var(--sf-success)", "var(--sf-warning)", "var(--sf-info)", "var(--sf-danger)", "var(--sf-accent-soft)"] as const;

interface ComputedSlice extends DonutSlice {
    color: string;
    pct: number;
}

const DonutChartPanel = ({ slices, centerLabel, centerValue, height = 220, loading = false, emptyMessage, className = "", onSliceClick, legendOrientation = "vertical", showLegend = true, valueFormatter }: DonutChartPanelProps) => {
    if (loading) return <ChartLoadingState height={height} className={className} />;
    if (!slices || slices.length === 0) return <ChartEmptyState message={emptyMessage} height={height} className={className} />;

    const total = slices.reduce((sum, slice) => sum + slice.value, 0);
    const computed: ComputedSlice[] = slices.map((slice, index) => {
        const pct = slice.pct ?? (total > 0 ? (slice.value / total) * 100 : 0);
        const fallback = DEFAULT_COLORS[index % DEFAULT_COLORS.length] ?? DEFAULT_COLORS[0];
        const color = slice.color ?? fallback;
        return { ...slice, pct, color };
    });

    const legendItems: ChartLegendItem[] = computed.map((slice) => ({
        key: slice.key,
        label: slice.label,
        color: slice.color,
        value: valueFormatter ? valueFormatter(slice.value) : formatNumber(slice.value),
        pct: slice.pct,
        onClick: onSliceClick ? () => onSliceClick(slice) : undefined,
    }));

    return (
        <div className={`rpt-chart-panel rpt-donut-chart ${className}`.trim()}>
            <div className="rpt-donut-chart__chart" style={{ height }}>
                <ResponsiveContainer width="100%" height="100%">
                    <PieChart>
                        <Pie
                            data={computed}
                            dataKey="value"
                            nameKey="label"
                            innerRadius="62%"
                            outerRadius="86%"
                            paddingAngle={2}
                            stroke="var(--sf-surface)"
                            strokeWidth={2}
                            onClick={onSliceClick ? (_: unknown, index: number) => { const slice = computed[index]; if (slice) onSliceClick(slice); } : undefined}
                        >
                            {computed.map((slice) => (
                                <Cell key={slice.key} fill={slice.color} />
                            ))}
                        </Pie>
                        <Tooltip content={<ChartTooltip valueFormatter={(value) => (valueFormatter ? valueFormatter(Number(value)) : formatNumber(Number(value)))} />} />
                    </PieChart>
                </ResponsiveContainer>
                {(centerValue || centerLabel) && (
                    <div className="rpt-donut-chart__center">
                        {centerValue && <span className="rpt-donut-chart__center-value">{centerValue}</span>}
                        {centerLabel && <span className="rpt-donut-chart__center-label">{centerLabel}</span>}
                    </div>
                )}
            </div>
            {showLegend && <ChartLegend items={legendItems} orientation={legendOrientation} className="rpt-donut-chart__legend" />}
        </div>
    );
};

export default DonutChartPanel;