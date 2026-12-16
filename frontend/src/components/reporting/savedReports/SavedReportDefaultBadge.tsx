// frontend/src/components/reporting/savedReports/SavedReportDefaultBadge.tsx

import { Star } from "lucide-react";

export interface SavedReportDefaultBadgeProps {
    className?: string;
}

const SavedReportDefaultBadge = ({ className = "" }: SavedReportDefaultBadgeProps) => (
    <span className={`rpt-pill rpt-pill--violet rpt-pill--sm rpt-default-badge ${className}`.trim()}>
        <span className="rpt-pill__icon"><Star size={12} /></span>
        <span className="rpt-pill__label">Default</span>
    </span>
);

export default SavedReportDefaultBadge;