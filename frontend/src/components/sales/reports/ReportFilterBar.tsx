// frontend/src/components/sales/reports/ReportFilterBar.tsx

import { SalesToolbar } from "../common";

interface ReportFilterBarProps {
    startDate: string;
    endDate: string;
    onStartDateChange: (value: string) => void;
    onEndDateChange: (value: string) => void;
    rightActions?: React.ReactNode;
}

export const ReportFilterBar = ({ startDate, endDate, onStartDateChange, onEndDateChange, rightActions }: ReportFilterBarProps) => {
    const left = (
        <div className="sls-flex sls-gap-2">
            <input type="date" className="sls-input" value={startDate} onChange={(e) => onStartDateChange(e.target.value)} />
            <span className="sls-text-muted sls-self-center">to</span>
            <input type="date" className="sls-input" value={endDate} onChange={(e) => onEndDateChange(e.target.value)} />
        </div>
    );

    return <SalesToolbar left={left} right={rightActions || <></>} />;
};

export default ReportFilterBar;