// frontend/src/components/reporting/common/ReportLoadingOverlay.tsx

import type { ReactNode } from "react";

export interface ReportLoadingOverlayProps {
    visible: boolean;
    label?: string;
    children?: ReactNode;
    className?: string;
}

const ReportLoadingOverlay = ({ visible, label = "Loading…", children, className = "" }: ReportLoadingOverlayProps) => (
    <div className={`rpt-loading-overlay-wrap ${className}`.trim()}>
        {children}
        {visible && (
            <div className="rpt-loading-overlay" role="status" aria-live="polite">
                <div className="rpt-loading-overlay__content">
                    <span className="rpt-spinner rpt-spinner--lg" aria-hidden="true" />
                    <span className="rpt-loading-overlay__label">{label}</span>
                </div>
            </div>
        )}
    </div>
);

export default ReportLoadingOverlay;