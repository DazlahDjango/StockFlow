// frontend/src/components/reporting/common/ReportErrorBanner.tsx

import { LuX, LuTriangleAlert } from "react-icons/lu";

export interface ReportErrorBannerProps {
    message: string;
    onDismiss?: () => void;
    onRetry?: () => void;
    className?: string;
}

const ReportErrorBanner = ({ message, onDismiss, onRetry, className = "" }: ReportErrorBannerProps) => (
    <div className={`rpt-error-banner ${className}`.trim()} role="alert">
        <LuTriangleAlert size={16} />
        <span className="rpt-error-banner__message">{message}</span>
        <div className="rpt-error-banner__actions">
            {onRetry && (
                <button type="button" className="rpt-btn rpt-btn--ghost rpt-btn--sm" onClick={onRetry}>
                    Retry
                </button>
            )}
            {onDismiss && (
                <button type="button" className="rpt-icon-btn" onClick={onDismiss} aria-label="Dismiss error">
                    <LuX size={16} />
                </button>
            )}
        </div>
    </div>
);

export default ReportErrorBanner;