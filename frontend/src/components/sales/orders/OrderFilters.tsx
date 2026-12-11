// frontend/src/components/sales/orders/OrderFilters.tsx

import { Search } from "lucide-react";
import { SalesToolbar } from "../common";

interface OrderFiltersProps {
    searchTerm: string;
    onSearchChange: (value: string) => void;
    statusFilter: string;
    onStatusChange: (value: string) => void;
    viewMode: "grid" | "table";
    onViewModeChange: (mode: "grid" | "table") => void;
    actionButton?: React.ReactNode;
}

export const OrderFilters = ({ searchTerm, onSearchChange, statusFilter, onStatusChange, viewMode, onViewModeChange, actionButton }: OrderFiltersProps) => {
    const left = (
        <div className="sls-input-group">
            <Search size={16} className="sls-input-icon" />
            <input type="text" placeholder="Search orders..." className="sls-input sls-input-with-icon" value={searchTerm} onChange={(e) => onSearchChange(e.target.value)} />
        </div>
    );

    const center = (
        <div className="sls-flex sls-gap-2">
            <select className="sls-select" value={statusFilter} onChange={(e) => onStatusChange(e.target.value)}>
                <option value="">All Statuses</option>
                <option value="draft">Draft</option>
                <option value="pending_approval">Pending Approval</option>
                <option value="confirmed">Confirmed</option>
                <option value="reserved">Reserved</option>
                <option value="dispatched">Dispatched</option>
                <option value="completed">Completed</option>
                <option value="cancelled">Cancelled</option>
            </select>
        </div>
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

export default OrderFilters;