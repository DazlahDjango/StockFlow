// frontend/src/components/sales/fulfilments/FulfilmentFilters.tsx

import { Search } from "lucide-react";
import { SalesToolbar } from "../common";

interface FulfilmentFiltersProps {
    searchTerm: string;
    onSearchChange: (value: string) => void;
    statusFilter: string;
    onStatusChange: (value: string) => void;
    viewMode: "grid" | "table";
    onViewModeChange: (mode: "grid" | "table") => void;
    actionButton?: React.ReactNode;
}

export const FulfilmentFilters = ({ searchTerm, onSearchChange, statusFilter, onStatusChange, viewMode, onViewModeChange, actionButton }: FulfilmentFiltersProps) => {
    const left = (
        <div className="sls-input-group">
            <Search size={16} className="sls-input-icon" />
            <input type="text" placeholder="Search fulfilments..." className="sls-input sls-input-with-icon" value={searchTerm} onChange={(e) => onSearchChange(e.target.value)} />
        </div>
    );

    const center = (
        <select className="sls-select" value={statusFilter} onChange={(e) => onStatusChange(e.target.value)}>
            <option value="">All Statuses</option>
            <option value="pending">Pending</option>
            <option value="picking">Picking</option>
            <option value="picked">Picked</option>
            <option value="packing">Packing</option>
            <option value="packed">Packed</option>
            <option value="ready_for_dispatch">Ready for Dispatch</option>
            <option value="dispatched">Dispatched</option>
            <option value="cancelled">Cancelled</option>
            <option value="failed">Failed</option>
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

export default FulfilmentFilters;