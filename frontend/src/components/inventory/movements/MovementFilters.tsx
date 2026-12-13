import { type FC } from "react";
import { Search } from "lucide-react";
import { MOVEMENT_DIRECTION_OPTIONS, MOVEMENT_TYPE_OPTIONS } from "@/constants/custom/inventory";

interface MovementFiltersProps {
    search: string;
    onSearchChange: (val: string) => void;
    typeFilter: string;
    onTypeChange: (val: string) => void;
    directionFilter: string;
    onDirectionChange: (val: string) => void;
}

export const MovementFilters: FC<MovementFiltersProps> = ({
    search,
    onSearchChange,
    typeFilter,
    onTypeChange,
    directionFilter,
    onDirectionChange,
}) => {
    return (
        <div className="inv-filters-bar">
            <div className="inv-search-wrapper">
                <Search className="inv-search-icon" size={16} />
                <input
                    type="text"
                    className="inv-input inv-input-search"
                    placeholder="Search reference or product..."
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
            <select className="inv-input inv-select-compact" value={directionFilter} onChange={(e) => onDirectionChange(e.target.value)}>
                <option value="">All Directions</option>
                {MOVEMENT_DIRECTION_OPTIONS.map((opt) => (
                    <option key={opt.value} value={opt.value}>{opt.label}</option>
                ))}
            </select>
        </div>
    );
};

export default MovementFilters;