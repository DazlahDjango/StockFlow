import { type FC } from "react";
import { Search } from "lucide-react";
import { MOVEMENT_TYPE_OPTIONS } from "@/constants/custom/inventory";

interface ReasonFiltersProps {
    search: string;
    onSearchChange: (val: string) => void;
    typeFilter: string;
    onTypeChange: (val: string) => void;
    activeFilter: string;
    onActiveChange: (val: string) => void;
}

export const ReasonFilters: FC<ReasonFiltersProps> = ({
    search,
    onSearchChange,
    typeFilter,
    onTypeChange,
    activeFilter,
    onActiveChange,
}) => {
    return (
        <div className="inv-filters-bar">
            <div className="inv-search-wrapper">
                <Search className="inv-search-icon" size={16} />
                <input
                    type="text"
                    className="inv-input inv-input-search"
                    placeholder="Search code or label..."
                    value={search}
                    onChange={(e) => onSearchChange(e.target.value)}
                />
            </div>
            <select className="inv-input inv-select-compact" value={typeFilter} onChange={(e) => onTypeChange(e.target.value)}>
                <option value="">All Types</option>
                {MOVEMENT_TYPE_OPTIONS.map((opt) => (
                    <option key={opt.value} value={opt.value}>{opt.label}</option>
                ))}
            </select>
            <select className="inv-input inv-select-compact" value={activeFilter} onChange={(e) => onActiveChange(e.target.value)}>
                <option value="">All Statuses</option>
                <option value="true">Active</option>
                <option value="false">Inactive</option>
            </select>
        </div>
    );
};

export default ReasonFilters;