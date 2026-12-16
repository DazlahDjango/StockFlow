// frontend/src/components/reporting/dashboard/AutomationCard.tsx

import { RefreshCw, Bell, ArrowRight } from "lucide-react";

export interface AutomationCardProps {
    title?: string;
    description?: string;
    ctaLabel?: string;
    onCta?: () => void;
    available?: boolean;
    unavailableReason?: string;
    className?: string;
}

const AutomationCard = ({ title = "Automate reordering", description = "Set reorder points and let StockFlow alert you before stock runs out.", ctaLabel = "Set up automation", onCta, available = true, unavailableReason = "Upgrade your plan to enable automation.", className = "" }: AutomationCardProps) => (
    <div className={`rpt-automation-card ${className}`.trim()}>
        <div className="rpt-automation-card__icon">
            <RefreshCw size={20} />
        </div>
        <div className="rpt-automation-card__content">
            <h3 className="rpt-automation-card__title">{title}</h3>
            <p className="rpt-automation-card__description">{description}</p>
            <ul className="rpt-automation-card__features">
                <li><Bell size={12} /> Low-stock alerts</li>
                <li><RefreshCw size={12} /> Suggested reorder quantities</li>
            </ul>
        </div>
        <div className="rpt-automation-card__footer">
            {available ? (
                <button type="button" className="rpt-btn rpt-btn--primary rpt-btn--sm" onClick={onCta}>
                    <span>{ctaLabel}</span>
                    <ArrowRight size={14} />
                </button>
            ) : (
                <span className="rpt-automation-card__unavailable">{unavailableReason}</span>
            )}
        </div>
    </div>
);

export default AutomationCard;