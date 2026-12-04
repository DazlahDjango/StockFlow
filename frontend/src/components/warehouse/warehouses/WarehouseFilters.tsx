import { Search, Filter } from "lucide-react";
import type { WarehouseListParams } from "@/services/warehouse/warehouse.service";

interface WarehouseFiltersProps {
    filters: WarehouseListParams;
    onChange: (filters: WarehouseListParams) => void;
}

export const WarehouseFilters = ({ filters, onChange }: WarehouseFiltersProps) => {
    return (
        <div className="war-filters">
            <div className="war-search-wrap">
                <Search size={16} className="war-search-icon" />
                <input className="war-input war-search-input" placeholder="Search warehouses by name, code, or city..." value={filters.search || ""} onChange={(e) => onChange({ ...filters, search: e.target.value })} />
            </div>
            <div className="war-filter-group">
                <Filter size={16} className="war-text-muted" />
                <select className="war-select" value={filters.status || ""} onChange={(e) => onChange({ ...filters, status: e.target.value || undefined })}>
                    <option value="">All Statuses</option>
                    <option value="active">Active</option>
                    <option value="draft">Draft</option>
                    <option value="suspended">Suspended</option>
                    <option value="archived">Archived</option>
                </select>
            </div>
        </div>
    );
};

export default WarehouseFilters;