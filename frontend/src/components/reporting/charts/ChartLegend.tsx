// frontend/src/components/reporting/charts/ChartLegend.tsx

export interface ChartLegendItem {
    key: string;
    label: string;
    color: string;
    value?: string | number;
    pct?: number;
    active?: boolean;
    onClick?: () => void;
}

export interface ChartLegendProps {
    items: ChartLegendItem[];
    orientation?: "horizontal" | "vertical";
    className?: string;
}

const ChartLegend = ({ items, orientation = "vertical", className = "" }: ChartLegendProps) => (
    <ul className={`rpt-chart-legend rpt-chart-legend--${orientation} ${className}`.trim()}>
        {items.map((item) => {
            const Tag = item.onClick ? "button" : "div";
            return (
                <li key={item.key} className="rpt-chart-legend__item">
                    <Tag
                        type={item.onClick ? "button" : undefined}
                        className={`rpt-chart-legend__entry ${item.active ? "rpt-chart-legend__entry--active" : ""} ${item.onClick ? "rpt-chart-legend__entry--clickable" : ""}`.trim()}
                        onClick={item.onClick}
                    >
                        <span className="rpt-chart-legend__dot" style={{ backgroundColor: item.color }} />
                        <span className="rpt-chart-legend__label">{item.label}</span>
                        {item.value !== undefined && <span className="rpt-chart-legend__value">{item.value}</span>}
                        {item.pct !== undefined && <span className="rpt-chart-legend__pct">{item.pct.toFixed(1)}%</span>}
                    </Tag>
                </li>
            );
        })}
    </ul>
);

export default ChartLegend;