// frontend/src/components/reporting/common/ReportScopeBar.tsx

import { useReportingContext } from "@/contexts/reporting";
import DateRangePicker from "./DateRangePicker";
import WarehouseScopeSelector from "./WarehouseScopeSelector";
import PeriodLabel from "./PeriodLabel";
import type { Warehouse } from "@/types/warehouse";

export interface ReportScopeBarProps {
    warehouses?: Warehouse[];
    showPeriod?: boolean;
    showWarehouse?: boolean;
    showDateRange?: boolean;
    className?: string;
}

const ReportScopeBar = ({ warehouses = [], showPeriod = true, showWarehouse = true, showDateRange = true, className = "" }: ReportScopeBarProps) => {
    const { dateRange, days, setDateRange, resetDateRange } = useReportingContext();
    return (
        <div className={`rpt-scope-bar ${className}`.trim()}>
            {showDateRange && (
                <DateRangePicker
                    start={dateRange.start}
                    end={dateRange.end}
                    onChange={(range) => setDateRange(range)}
                    onReset={() => resetDateRange()}
                />
            )}
            {showPeriod && <PeriodLabel days={days} />}
            {showWarehouse && <WarehouseScopeSelector warehouses={warehouses} />}
        </div>
    );
};

export default ReportScopeBar;