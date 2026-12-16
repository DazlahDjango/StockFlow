// frontend/src/components/reporting/common/ReportSkeleton.tsx

export interface ReportSkeletonProps {
    lines?: number;
    variant?: "text" | "card" | "table" | "chart";
    className?: string;
}

const ReportSkeleton = ({ lines = 3, variant = "text", className = "" }: ReportSkeletonProps) => {
    if (variant === "card") {
        return (
            <div className={`rpt-skeleton rpt-skeleton--card ${className}`.trim()} aria-hidden="true">
                <div className="rpt-skeleton__line rpt-skeleton__line--lg" />
                <div className="rpt-skeleton__line rpt-skeleton__line--md" />
                <div className="rpt-skeleton__line rpt-skeleton__line--sm" />
            </div>
        );
    }
    if (variant === "table") {
        return (
            <div className={`rpt-skeleton rpt-skeleton--table ${className}`.trim()} aria-hidden="true">
                {Array.from({ length: lines }).map((_, i) => (
                    <div key={i} className="rpt-skeleton__row">
                        <div className="rpt-skeleton__cell rpt-skeleton__cell--lg" />
                        <div className="rpt-skeleton__cell rpt-skeleton__cell--md" />
                        <div className="rpt-skeleton__cell rpt-skeleton__cell--sm" />
                    </div>
                ))}
            </div>
        );
    }
    if (variant === "chart") {
        return (
            <div className={`rpt-skeleton rpt-skeleton--chart ${className}`.trim()} aria-hidden="true">
                <div className="rpt-skeleton__chart-bars">
                    {Array.from({ length: 7 }).map((_, i) => (
                        <div key={i} className="rpt-skeleton__chart-bar" style={{ height: `${30 + ((i * 13) % 60)}%` }} />
                    ))}
                </div>
            </div>
        );
    }
    return (
        <div className={`rpt-skeleton rpt-skeleton--text ${className}`.trim()} aria-hidden="true">
            {Array.from({ length: lines }).map((_, i) => (
                <div key={i} className={`rpt-skeleton__line ${i === lines - 1 ? "rpt-skeleton__line--sm" : "rpt-skeleton__line--full"}`} />
            ))}
        </div>
    );
};

export default ReportSkeleton;