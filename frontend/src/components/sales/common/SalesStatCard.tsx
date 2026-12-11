// frontend/src/components/sales/common/SalesStatCard.tsx

import type { ReactNode } from "react";
import { ArrowDownRight, ArrowUpRight, Minus } from "lucide-react";

interface SalesStatCardProps {
    title: string;
    value: string | number;
    trend?: number;
    trendLabel?: string;
    icon?: ReactNode;
    variant?: "default" | "primary" | "success" | "warning" | "danger";
}

export const SalesStatCard = ({ title, value, trend, trendLabel, icon, variant = "default" }: SalesStatCardProps) => {
    const renderTrend = () => {
        if (trend === undefined) return null;
        if (trend > 0) return <span className="sls-stat-trend sls-trend-up"><ArrowUpRight size={14} />{trend}%</span>;
        if (trend < 0) return <span className="sls-stat-trend sls-trend-down"><ArrowDownRight size={14} />{Math.abs(trend)}%</span>;
        return <span className="sls-stat-trend sls-trend-neutral"><Minus size={14} />0%</span>;
    };

    return (
        <div className={`sls-stat-card sls-stat-${variant}`}>
            <div className="sls-stat-header">
                <span className="sls-stat-title">{title}</span>
                {icon && <span className="sls-stat-icon">{icon}</span>}
            </div>
            <div className="sls-stat-value">{value}</div>
            {(trend !== undefined || trendLabel) && (
                <div className="sls-stat-footer">
                    {renderTrend()}
                    {trendLabel && <span className="sls-stat-trend-label">{trendLabel}</span>}
                </div>
            )}
        </div>
    );
};

export default SalesStatCard;