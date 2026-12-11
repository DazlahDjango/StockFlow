// frontend/src/components/sales/returns/ReturnFilters.tsx

import { Search } from "lucide-react";
import { SalesToolbar } from "../common";

interface ReturnFiltersProps {
    searchTerm: string;
    onSearchChange: (value: string) => void;
    statusFilter: string;
    onStatusChange: (value: string) => void;
    viewMode: "grid" | "table";
    onViewModeChange: (mode: "grid" | "table") => void;
    actionButton?: React.ReactNode;
}

export const ReturnFilters = ({ searchTerm, onSearchChange, statusFilter, onStatusChange, viewMode, onViewModeChange, actionButton }: ReturnFiltersProps) => {
    const left = (
        <div className="sls-input-group">
            <Search size={16} className="sls-input-icon" />
            <input type="text" placeholder="Search return #..." className="sls-input sls-input-with-icon" value={searchTerm} onChange={(e) => onSearchChange(e.target.value)} />
        </div>
    );

    const center = (
        <select className="sls-select" value={statusFilter} onChange={(e) => onStatusChange(e.target.value)}>
            <option value="">All Statuses</option>
            <option value="requested">Requested</option>
            <option value="pending_approval">Pending Approval</option>
            <option value="approved">Approved</option>
            <option value="rejected">Rejected</option>
            <option value="received">Received</option>
            <option value="inspecting">Inspecting</option>
            <option value="restocked">Restocked</option>
            <option value="written_off">Written Off</option>
            <option value="completed">Completed</option>
            <option value="cancelled">Cancelled</option>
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

export default ReturnFilters;