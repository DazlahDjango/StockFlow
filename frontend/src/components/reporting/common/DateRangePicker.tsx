// frontend/src/components/reporting/common/DateRangePicker.tsx

import { LuCalendarDays } from "react-icons/lu";

export interface DateRangePickerProps {
    start: string;
    end: string;
    onChange: (range: { start: string; end: string }) => void;
    onReset?: () => void;
    className?: string;
    compact?: boolean;
}

const DateRangePicker = ({ start, end, onChange, onReset, className = "", compact = false }: DateRangePickerProps) => (
    <div className={`rpt-date-range ${compact ? "rpt-date-range--compact" : ""} ${className}`.trim()}>
        <span className="rpt-date-range__icon">
            <LuCalendarDays size={14} />
        </span>
        <input
            type="date"
            className="rpt-date-range__input"
            value={start}
            onChange={(e) => onChange({ start: e.target.value, end })}
            aria-label="Start date"
        />
        <span className="rpt-date-range__sep">→</span>
        <input
            type="date"
            className="rpt-date-range__input"
            value={end}
            onChange={(e) => onChange({ start, end: e.target.value })}
            aria-label="End date"
        />
        {onReset && (
            <button type="button" className="rpt-btn rpt-btn--ghost rpt-btn--sm" onClick={onReset}>
                Reset
            </button>
        )}
    </div>
);

export default DateRangePicker;