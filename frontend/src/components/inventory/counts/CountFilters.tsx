import { type FC } from "react";
import { Search } from "lucide-react";
import { COUNT_STATUS_OPTIONS } from "@/constants/custom/inventory";

interface CountFiltersProps {
    search: string;
    onSearchChange: (val: string) => void;
    statusFilter: string;
    onStatusChange: (val: string) => void;
}

export const CountFilters: FC<CountFiltersProps> = ({
    search,
    onSearchChange,
    statusFilter,
    onStatusChange,
}) => {
    return (
        <div className="inv-filters-bar">
            <div className="inv-search-wrapper">
                <Search className="inv-search-icon" size={16} />
                <input
                    type="text"
                    className="inv-input inv-input-search"
                    placeholder="Search by Count ID or Warehouse..."
                    value={search}
                    onChange={(e) => onSearchChange(e.target.value)}
                />
            </div>
            <select className="inv-input inv-select-compact" value={statusFilter} onChange={(e) => onStatusChange(e.target.value)}>
                <option value="">All Statuses</option>
                {COUNT_STATUS_OPTIONS.map((opt) => (
                    <option key={opt.value} value={opt.value}>{opt.label}</option>
                ))}
            </select>
        </div>
    );
};

export default CountFilters;