// frontend/src/components/reporting/charts/ChartLoadingState.tsx

export interface ChartLoadingStateProps {
    height?: number;
    className?: string;
}

const ChartLoadingState = ({ height = 220, className = "" }: ChartLoadingStateProps) => (
    <div className={`rpt-chart-loading ${className}`.trim()} style={{ minHeight: height }} aria-hidden="true">
        <div className="rpt-chart-loading__bars">
            {Array.from({ length: 8 }).map((_, index) => (
                <div key={index} className="rpt-chart-loading__bar" style={{ height: `${25 + ((index * 17) % 60)}%` }} />
            ))}
        </div>
    </div>
);

export default ChartLoadingState;