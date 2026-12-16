// frontend/src/components/reporting/common/ReportPanel.tsx

import type { ReactNode } from "react";

export interface ReportPanelProps {
    title?: string;
    subtitle?: string;
    actions?: ReactNode;
    loading?: boolean;
    error?: string | null;
    empty?: boolean;
    emptyMessage?: string;
    headerExtra?: ReactNode;
    children?: ReactNode;
    className?: string;
    footer?: ReactNode;
    onRetry?: () => void;
}

const ReportPanel = ({ title, subtitle, actions, loading = false, error = null, empty = false, emptyMessage, headerExtra, children, className = "", footer, onRetry }: ReportPanelProps) => {
    const hasHeader = Boolean(title || subtitle || actions || headerExtra);
    return (
        <section className={`rpt-panel ${className}`.trim()}>
            {hasHeader && (
                <header className="rpt-panel__header">
                    <div className="rpt-panel__heading">
                        {title && <h3 className="rpt-panel__title">{title}</h3>}
                        {subtitle && <p className="rpt-panel__subtitle">{subtitle}</p>}
                        {headerExtra && <div className="rpt-panel__header-extra">{headerExtra}</div>}
                    </div>
                    {actions && <div className="rpt-panel__actions">{actions}</div>}
                </header>
            )}
            <div className="rpt-panel__body">
                {loading ? (
                    <div className="rpt-panel__loading">
                        <span className="rpt-spinner" aria-hidden="true" />
                        <span className="rpt-panel__loading-text">Loading…</span>
                    </div>
                ) : error ? (
                    <div className="rpt-panel__error" role="alert">
                        <p className="rpt-panel__error-text">{error}</p>
                        {onRetry && (
                            <button type="button" className="rpt-btn rpt-btn--secondary rpt-btn--sm" onClick={onRetry}>
                                Retry
                            </button>
                        )}
                    </div>
                ) : empty ? (
                    <div className="rpt-panel__empty">
                        <p className="rpt-panel__empty-text">{emptyMessage ?? "No data available."}</p>
                    </div>
                ) : (
                    children
                )}
            </div>
            {footer && <footer className="rpt-panel__footer">{footer}</footer>}
        </section>
    );
};

export default ReportPanel;