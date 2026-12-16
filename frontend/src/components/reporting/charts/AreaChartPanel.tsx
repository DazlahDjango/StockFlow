// frontend/src/components/reporting/charts/AreaChartPanel.tsx

import { Area, AreaChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import ChartTooltip from "./ChartTooltip";
import ChartEmptyState from "./ChartEmptyState";
import ChartLoadingState from "./ChartLoadingState";
import { formatDate, formatNumber } from "@/utils/reporting";

export interface AreaChartSeries {
    key: string;
    label: string;
    color?: string;
    fillOpacity?: number;
    stackId?: string;
}

export interface AreaChartPanelProps {
    data: Array<Record<string, unknown>>;
    series: AreaChartSeries[];
    xKey?: string;
    height?: number;
    loading?: boolean;
    showGrid?: boolean;
    emptyMessage?: string;
    className?: string;
    valueFormatter?: (value: number) => string;
}

const AreaChartPanel = ({ data, series, xKey = "date", height = 260, loading = false, showGrid = true, emptyMessage, className = "", valueFormatter }: AreaChartPanelProps) => {
    if (loading) return <ChartLoadingState height={height} className={className} />;
    if (!data || data.length === 0) return <ChartEmptyState message={emptyMessage} height={height} className={className} />;

    const formatX = (value: unknown) => {
        const str = String(value ?? "");
        return /^\d{4}-\d{2}-\d{2}/.test(str) ? formatDate(str) : str;
    };
    const formatY = (value: number) => (valueFormatter ? valueFormatter(value) : formatNumber(value));

    return (
        <div className={`rpt-chart-panel rpt-area-chart ${className}`.trim()} style={{ width: "100%", height }}>
            <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={data} margin={{ top: 8, right: 12, bottom: 8, left: 0 }}>
                    {showGrid && <CartesianGrid stroke="var(--sf-border)" strokeDasharray="3 3" vertical={false} />}
                    <XAxis dataKey={xKey} tickFormatter={formatX} tick={{ fill: "var(--sf-text-muted)", fontSize: 11 }} axisLine={false} tickLine={false} />
                    <YAxis tickFormatter={formatY} tick={{ fill: "var(--sf-text-muted)", fontSize: 11 }} axisLine={false} tickLine={false} width={48} />
                    <Tooltip content={<ChartTooltip labelFormatter={formatX} valueFormatter={(value) => formatY(Number(value))} />} cursor={{ stroke: "var(--sf-border)", strokeDasharray: "3 3" }} />
                    {series.map((s) => {
                        const color = s.color ?? "var(--sf-primary)";
                        return (
                            <Area
                                key={s.key}
                                type="monotone"
                                dataKey={s.key}
                                name={s.label}
                                stroke={color}
                                fill={color}
                                fillOpacity={s.fillOpacity ?? 0.16}
                                stackId={s.stackId}
                                strokeWidth={2}
                            />
                        );
                    })}
                </AreaChart>
            </ResponsiveContainer>
        </div>
    );
};

export default AreaChartPanel;