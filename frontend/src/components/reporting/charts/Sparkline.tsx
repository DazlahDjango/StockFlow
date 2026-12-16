// frontend/src/components/reporting/charts/Sparkline.tsx

import { Line, LineChart, ResponsiveContainer } from "recharts";

export interface SparklinePoint {
    value: number;
}

export interface SparklineProps {
    data: SparklinePoint[];
    color?: string;
    height?: number;
    width?: number;
    className?: string;
}

const Sparkline = ({ data, color = "var(--sf-primary)", height = 32, width = 80, className = "" }: SparklineProps) => {
    if (!data || data.length === 0) return null;
    return (
        <div className={`rpt-sparkline ${className}`.trim()} style={{ width, height }}>
            <ResponsiveContainer width="100%" height="100%">
                <LineChart data={data} margin={{ top: 2, right: 2, bottom: 2, left: 2 }}>
                    <Line type="monotone" dataKey="value" stroke={color} strokeWidth={1.5} dot={false} isAnimationActive={false} />
                </LineChart>
            </ResponsiveContainer>
        </div>
    );
};

export default Sparkline;