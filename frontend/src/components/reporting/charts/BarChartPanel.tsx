// frontend/src/components/reporting/charts/BarChartPanel.tsx

import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import ChartTooltip from "./ChartTooltip";
import ChartEmptyState from "./ChartEmptyState";
import ChartLoadingState from "./ChartLoadingState";
import { formatDate, formatNumber } from "@/utils/reporting";

export interface BarChartSeries {
    key: string;
    label: string;
    color?: string;
    stackId?: string;
}

export interface BarChartPanelProps {
    data: Array<Record<string, unknown>>;
    series: BarChartSeries[];
    xKey?: string;
    height?: number;
    loading?: boolean;
    showGrid?: boolean;
    emptyMessage?: string;
    className?: string;
    valueFormatter?: (value: number) => string;
}

const BarChartPanel = ({ data, series, xKey = "date", height = 240, loading = false, showGrid = true, emptyMessage, className = "", valueFormatter }: BarChartPanelProps) => {
    if (loading) return <ChartLoadingState height={height} className={className} />;
    if (!data || data.length === 0) return <ChartEmptyState message={emptyMessage} height={height} className={className} />;

    const formatX = (value: unknown) => {
        const str = String(value ?? "");
        return /^\d{4}-\d{2}-\d{2}/.test(str) ? formatDate(str) : str;
    };
    const formatY = (value: number) => (valueFormatter ? valueFormatter(value) : formatNumber(value));

    return (
        <div className={`rpt-chart-panel rpt-bar-chart ${className}`.trim()} style={{ width: "100%", height }}>
            <ResponsiveContainer width="100%" height="100%">
                <BarChart data={data} margin={{ top: 8, right: 12, bottom: 8, left: 0 }}>
                    {showGrid && <CartesianGrid stroke="var(--sf-border)" strokeDasharray="3 3" vertical={false} />}
                    <XAxis dataKey={xKey} tickFormatter={formatX} tick={{ fill: "var(--sf-text-muted)", fontSize: 11 }} axisLine={false} tickLine={false} />
                    <YAxis tickFormatter={formatY} tick={{ fill: "var(--sf-text-muted)", fontSize: 11 }} axisLine={false} tickLine={false} width={48} />
                    <Tooltip content={<ChartTooltip labelFormatter={formatX} valueFormatter={(value) => formatY(Number(value))} />} cursor={{ fill: "var(--sf-surface-hover)" }} />
                    {series.map((s) => (
                        <Bar
                            key={s.key}
                            dataKey={s.key}
                            name={s.label}
                            fill={s.color ?? "var(--sf-primary)"}
                            stackId={s.stackId}
                            radius={[4, 4, 0, 0]}
                        />
                    ))}
                </BarChart>
            </ResponsiveContainer>
        </div>
    );
};

export default BarChartPanel;