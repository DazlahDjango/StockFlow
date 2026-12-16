// frontend/src/components/reporting/charts/MiniBarChart.tsx

import { Bar, BarChart, Cell, ResponsiveContainer } from "recharts";

export interface MiniBarChartItem {
    label: string;
    value: number;
    color?: string;
}

export interface MiniBarChartProps {
    items: MiniBarChartItem[];
    height?: number;
    className?: string;
    maxItems?: number;
}

const MiniBarChart = ({ items, height = 40, className = "", maxItems = 12 }: MiniBarChartProps) => {
    if (!items || items.length === 0) return null;
    const data = items.slice(0, maxItems);
    return (
        <div className={`rpt-mini-bar-chart ${className}`.trim()} style={{ width: "100%", height }}>
            <ResponsiveContainer width="100%" height="100%">
                <BarChart data={data} margin={{ top: 2, right: 2, bottom: 2, left: 2 }}>
                    <Bar dataKey="value" radius={[2, 2, 0, 0]}>
                        {data.map((item, index) => (
                            <Cell key={`${item.label}-${index}`} fill={item.color ?? "var(--sf-primary)"} />
                        ))}
                    </Bar>
                </BarChart>
            </ResponsiveContainer>
        </div>
    );
};

export default MiniBarChart;