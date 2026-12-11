// frontend/src/components/sales/reservations/ReservationFilters.tsx

import { Search } from "lucide-react";
import { SalesToolbar } from "../common";

interface ReservationFiltersProps {
    searchTerm: string;
    onSearchChange: (value: string) => void;
    statusFilter: string;
    onStatusChange: (value: string) => void;
    viewMode: "grid" | "table";
    onViewModeChange: (mode: "grid" | "table") => void;
    actionButton?: React.ReactNode;
}

export const ReservationFilters = ({ searchTerm, onSearchChange, statusFilter, onStatusChange, viewMode, onViewModeChange, actionButton }: ReservationFiltersProps) => {
    const left = (
        <div className="sls-input-group">
            <Search size={16} className="sls-input-icon" />
            <input type="text" placeholder="Search reference..." className="sls-input sls-input-with-icon" value={searchTerm} onChange={(e) => onSearchChange(e.target.value)} />
        </div>
    );

    const center = (
        <select className="sls-select" value={statusFilter} onChange={(e) => onStatusChange(e.target.value)}>
            <option value="">All Statuses</option>
            <option value="active">Active</option>
            <option value="partially_consumed">Partially Consumed</option>
            <option value="consumed">Consumed</option>
            <option value="released">Released</option>
            <option value="expired">Expired</option>
        </select>
    );

    const right = (
        <div className="sls-flex sls-gap-2">
            <div className="sls-btn-group">
                <button className={`sls-btn-toggle ${viewMode === "table" ? "active" : ""}`} onClick={() => onViewModeChange("table")}>Table</button>
                <button className={`sls-btn-toggle ${viewMode === "grid" ? "active" : ""}`} onClick={() => onViewModeChange("grid")}>Grid</button>
            </div>
            {actionButton}
        </div>
    );

    return <SalesToolbar left={left} right={right}>{center}</SalesToolbar>;
};

export default ReservationFilters;