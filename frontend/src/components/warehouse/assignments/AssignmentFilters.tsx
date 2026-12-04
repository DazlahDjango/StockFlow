import { Search, Filter } from "lucide-react";
import type { AssignmentListParams } from "@/services/warehouse/assignment.service";

interface AssignmentFiltersProps {
    filters: AssignmentListParams;
    onChange: (filters: AssignmentListParams) => void;
}

export const AssignmentFilters = ({ filters, onChange }: AssignmentFiltersProps) => {
    return (
        <div className="war-filters">
            <div className="war-search-wrap">
                <Search size={16} className="war-search-icon" />
                <input className="war-input war-search-input" placeholder="Search users..." value={filters.user || ""} onChange={(e) => onChange({ ...filters, user: e.target.value })} />
            </div>
            <div className="war-filter-group">
                <Filter size={16} className="war-text-muted" />
                <select className="war-select" value={filters.status || ""} onChange={(e) => onChange({ ...filters, status: e.target.value || undefined })}>
                    <option value="">All Statuses</option>
                    <option value="active">Active</option>
                    <option value="suspended">Suspended</option>
                    <option value="revoked">Revoked</option>
                </select>
            </div>
        </div>
    );
};

export default AssignmentFilters;