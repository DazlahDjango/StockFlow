// frontend/src/components/reporting/common/ReportErrorState.tsx

import { LuTriangleAlert, LuRefreshCw } from "react-icons/lu";

export interface ReportErrorStateProps {
    title?: string;
    message?: string;
    onRetry?: () => void;
    retryLabel?: string;
    className?: string;
    compact?: boolean;
}

const ReportErrorState = ({ title = "Something went wrong", message = "Unable to load report data.", onRetry, retryLabel = "Try again", className = "", compact = false }: ReportErrorStateProps) => (
    <div className={`rpt-error-state ${compact ? "rpt-error-state--compact" : ""} ${className}`.trim()} role="alert">
        <div className="rpt-error-state__icon">
            <LuTriangleAlert size={28} />
        </div>
        <p className="rpt-error-state__title">{title}</p>
        <p className="rpt-error-state__message">{message}</p>
        {onRetry && (
            <button type="button" className="rpt-btn rpt-btn--secondary rpt-btn--sm" onClick={onRetry}>
                <LuRefreshCw size={14} />
                <span>{retryLabel}</span>
            </button>
        )}
    </div>
);

export default ReportErrorState;