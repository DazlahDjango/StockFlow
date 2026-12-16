// frontend/src/components/reporting/charts/LineChartPanel.tsx

import { CartesianGrid, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import ChartTooltip from "./ChartTooltip";
import ChartEmptyState from "./ChartEmptyState";
import ChartLoadingState from "./ChartLoadingState";
import { formatDate, formatNumber } from "@/utils/reporting";

export interface LineChartSeries {
    key: string;
    label: string;
    color?: string;
    strokeWidth?: number;
}

export interface LineChartPanelProps {
    data: Array<Record<string, unknown>>;
    series: LineChartSeries[];
    xKey?: string;
    height?: number;
    loading?: boolean;
    showGrid?: boolean;
    showDots?: boolean;
    emptyMessage?: string;
    className?: string;
    valueFormatter?: (value: number) => string;
    onPointClick?: (payload: Record<string, unknown>) => void;
}

const LineChartPanel = ({ data, series, xKey = "date", height = 260, loading = false, showGrid = true, showDots = true, emptyMessage, className = "", valueFormatter, onPointClick }: LineChartPanelProps) => {
    if (loading) return <ChartLoadingState height={height} className={className} />;
    if (!data || data.length === 0) return <ChartEmptyState message={emptyMessage} height={height} className={className} />;

    const formatX = (value: unknown) => {
        const str = String(value ?? "");
        return /^\d{4}-\d{2}-\d{2}/.test(str) ? formatDate(str) : str;
    };
    const formatY = (value: number) => (valueFormatter ? valueFormatter(value) : formatNumber(value));

    return (
        <div className={`rpt-chart-panel rpt-line-chart ${className}`.trim()} style={{ width: "100%", height }}>
            <ResponsiveContainer width="100%" height="100%">
                <LineChart
                    data={data}
                    margin={{ top: 8, right: 12, bottom: 8, left: 0 }}
                    onClick={onPointClick ? (state: { activeLabel?: string | number } | null) => {
                        const label = state?.activeLabel;
                        if (label === undefined) return;
                        const match = data.find((row) => String(row[xKey]) === String(label));
                        if (match) onPointClick(match);
                    } : undefined}
                >
                    {showGrid && <CartesianGrid stroke="var(--sf-border)" strokeDasharray="3 3" vertical={false} />}
                    <XAxis dataKey={xKey} tickFormatter={formatX} tick={{ fill: "var(--sf-text-muted)", fontSize: 11 }} axisLine={false} tickLine={false} />
                    <YAxis tickFormatter={formatY} tick={{ fill: "var(--sf-text-muted)", fontSize: 11 }} axisLine={false} tickLine={false} width={48} />
                    <Tooltip content={<ChartTooltip labelFormatter={formatX} valueFormatter={(value) => formatY(Number(value))} />} cursor={{ stroke: "var(--sf-border)", strokeDasharray: "3 3" }} />
                    {series.map((s) => (
                        <Line
                            key={s.key}
                            type="monotone"
                            dataKey={s.key}
                            name={s.label}
                            stroke={s.color ?? "var(--sf-primary)"}
                            strokeWidth={s.strokeWidth ?? 2}
                            dot={showDots ? { r: 3, fill: s.color ?? "var(--sf-primary)", strokeWidth: 0 } : false}
                            activeDot={{ r: 5 }}
                        />
                    ))}
                </LineChart>
            </ResponsiveContainer>
        </div>
    );
};

export default LineChartPanel;