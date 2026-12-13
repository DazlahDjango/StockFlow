import { type FC } from "react";
import { Search } from "lucide-react";

interface BalanceFiltersProps {
    search: string;
    onSearchChange: (val: string) => void;
    warehouseFilter: string;
    onWarehouseChange: (val: string) => void;
    stockFilter: string;
    onStockChange: (val: string) => void;
}

export const BalanceFilters: FC<BalanceFiltersProps> = ({
    search,
    onSearchChange,
    warehouseFilter,
    onWarehouseChange,
    stockFilter,
    onStockChange,
}) => {
    return (
        <div className="inv-filters-bar">
            <div className="inv-search-wrapper">
                <Search className="inv-search-icon" size={16} />
                <input
                    type="text"
                    className="inv-input inv-input-search"
                    placeholder="Search by Product or Warehouse ID..."
                    value={search}
                    onChange={(e) => onSearchChange(e.target.value)}
                />
            </div>
            <select className="inv-input inv-select-compact" value={warehouseFilter} onChange={(e) => onWarehouseChange(e.target.value)}>
                <option value="">All Warehouses</option>
            </select>
            <select className="inv-input inv-select-compact" value={stockFilter} onChange={(e) => onStockChange(e.target.value)}>
                <option value="">All Stock Levels</option>
                <option value="in_stock">In Stock</option>
                <option value="out_of_stock">Out of Stock</option>
            </select>
        </div>
    );
};

export default BalanceFilters;