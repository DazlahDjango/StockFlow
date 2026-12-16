// frontend/src/components/reporting/common/PeriodLabel.tsx

import { LuCalendarDays } from "react-icons/lu";

export interface PeriodLabelProps {
    days: number;
    label?: string;
    className?: string;
}

const PeriodLabel = ({ days, label, className = "" }: PeriodLabelProps) => {
    const text = label ?? (days === 1 ? "Last 24 hours" : `Last ${days} days`);
    return (
        <span className={`rpt-period-label ${className}`.trim()}>
            <LuCalendarDays size={14} />
            <span>{text}</span>
        </span>
    );
};

export default PeriodLabel;