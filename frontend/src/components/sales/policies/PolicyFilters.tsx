// frontend/src/components/sales/policies/PolicyFilters.tsx

import { Search } from "lucide-react";
import { SalesToolbar } from "../common";

interface PolicyFiltersProps {
    searchTerm: string;
    onSearchChange: (value: string) => void;
    groupFilter: string;
    onGroupChange: (value: string) => void;
    viewMode: "grid" | "table";
    onViewModeChange: (mode: "grid" | "table") => void;
    actionButton?: React.ReactNode;
}

export const PolicyFilters = ({ searchTerm, onSearchChange, groupFilter, onGroupChange, viewMode, onViewModeChange, actionButton }: PolicyFiltersProps) => {
    const left = (
        <div className="sls-input-group">
            <Search size={16} className="sls-input-icon" />
            <input type="text" placeholder="Search policy key..." className="sls-input sls-input-with-icon" value={searchTerm} onChange={(e) => onSearchChange(e.target.value)} />
        </div>
    );

    const center = (
        <input type="text" placeholder="Filter by group..." className="sls-input" value={groupFilter} onChange={(e) => onGroupChange(e.target.value)} />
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

export default PolicyFilters;