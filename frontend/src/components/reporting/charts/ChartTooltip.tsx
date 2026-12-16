// frontend/src/components/reporting/charts/ChartTooltip.tsx

export interface ChartTooltipPayloadEntry {
    name?: string | number;
    value?: string | number;
    color?: string;
    dataKey?: string | number;
}

export interface ChartTooltipProps {
    active?: boolean;
    payload?: ChartTooltipPayloadEntry[];
    label?: unknown;
    labelFormatter?: (label: unknown) => string;
    valueFormatter?: (value: string | number, name: string | number) => string;
    className?: string;
}

const ChartTooltip = ({ active, payload, label, labelFormatter, valueFormatter, className = "" }: ChartTooltipProps) => {
    if (!active || !payload || payload.length === 0) return null;
    const resolvedLabel = labelFormatter ? labelFormatter(label) : String(label ?? "");
    return (
        <div className={`rpt-chart-tooltip ${className}`.trim()} role="tooltip">
            {resolvedLabel && <p className="rpt-chart-tooltip__label">{resolvedLabel}</p>}
            <ul className="rpt-chart-tooltip__list">
                {payload.map((entry, index) => {
                    const name = entry.name ?? "";
                    const value = entry.value ?? "";
                    const color = entry.color ?? "var(--sf-primary)";
                    const formatted = valueFormatter ? valueFormatter(value, name) : String(value);
                    return (
                        <li key={`${String(name)}-${index}`} className="rpt-chart-tooltip__row">
                            <span className="rpt-chart-tooltip__dot" style={{ backgroundColor: color }} />
                            <span className="rpt-chart-tooltip__name">{String(name)}</span>
                            <span className="rpt-chart-tooltip__value">{formatted}</span>
                        </li>
                    );
                })}
            </ul>
        </div>
    );
};

export default ChartTooltip;