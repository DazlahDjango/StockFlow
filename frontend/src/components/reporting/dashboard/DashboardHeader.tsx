// frontend/src/components/reporting/dashboard/DashboardHeader.tsx

import { Sun, CalendarDays, MapPin } from "lucide-react";
import PeriodLabel from "../common/PeriodLabel";
import DateRangePicker from "../common/DateRangePicker";
import WarehouseScopeSelector from "../common/WarehouseScopeSelector";
import { useReportingContext } from "@/contexts/reporting";
import type { Warehouse } from "@/types/warehouse";

export interface DashboardHeaderProps {
    firstName?: string;
    description?: string;
    warehouses?: Warehouse[];
    showControls?: boolean;
    onRefresh?: () => void;
    loading?: boolean;
    className?: string;
}

const DashboardHeader = ({ firstName = "there", description = "Here is what is happening with your inventory today.", warehouses = [], showControls = true, className = "" }: DashboardHeaderProps) => {
    const { dateRange, days, setDateRange, resetDateRange, isAllLocations, warehouseIds } = useReportingContext();
    const greeting = firstName ? `Good day, ${firstName}` : "Good day";
    return (
        <header className={`rpt-dashboard-header ${className}`.trim()}>
            <div className="rpt-dashboard-header__left">
                <div className="rpt-dashboard-header__title-row">
                    <Sun size={20} />
                    <h1 className="rpt-dashboard-header__title">{greeting}</h1>
                </div>
                <p className="rpt-dashboard-header__description">{description}</p>
            </div>
            {showControls && (
                <div className="rpt-dashboard-header__controls">
                    <div className="rpt-dashboard-header__location">
                        <MapPin size={14} />
                        <WarehouseScopeSelector warehouses={warehouses} compact />
                    </div>
                    <div className="rpt-dashboard-header__dates">
                        <CalendarDays size={14} />
                        <DateRangePicker
                            start={dateRange.start}
                            end={dateRange.end}
                            onChange={setDateRange}
                            onReset={() => resetDateRange()}
                            compact
                        />
                    </div>
                    <PeriodLabel days={days} />
                    {!isAllLocations && (
                        <span className="rpt-dashboard-header__scope-note">
                            {warehouseIds.length} warehouse{warehouseIds.length === 1 ? "" : "s"} selected
                        </span>
                    )}
                </div>
            )}
        </header>
    );
};

export default DashboardHeader;