// frontend/src/components/sales/availability/AvailabilityFilters.tsx

import { Search } from "lucide-react";
import { SalesToolbar } from "../common";

interface AvailabilityFiltersProps {
    searchTerm: string;
    onSearchChange: (value: string) => void;
    warehouseId: string;
    onWarehouseChange: (value: string) => void;
}

export const AvailabilityFilters = ({ searchTerm, onSearchChange, warehouseId, onWarehouseChange }: AvailabilityFiltersProps) => {
    const left = (
        <div className="sls-input-group">
            <Search size={16} className="sls-input-icon" />
            <input type="text" placeholder="Search product SKU..." className="sls-input sls-input-with-icon" value={searchTerm} onChange={(e) => onSearchChange(e.target.value)} />
        </div>
    );

    const center = (
        <input type="text" placeholder="Filter by Warehouse ID..." className="sls-input" value={warehouseId} onChange={(e) => onWarehouseChange(e.target.value)} />
    );

    return <SalesToolbar left={left} right={<></>}>{center}</SalesToolbar>;
};

export default AvailabilityFilters;