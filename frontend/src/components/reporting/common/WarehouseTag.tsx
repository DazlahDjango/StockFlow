// frontend/src/components/reporting/common/WarehouseTag.tsx

import { LuWarehouse } from "react-icons/lu";

export interface WarehouseTagProps {
    warehouseId: string | number | null;
    warehouseName?: string;
    className?: string;
}

const WarehouseTag = ({ warehouseId, warehouseName, className = "" }: WarehouseTagProps) => {
    const label = warehouseName ?? (warehouseId ? `WH ${warehouseId}` : "All locations");
    return (
        <span className={`rpt-warehouse-tag ${className}`.trim()}>
            <LuWarehouse size={12} />
            <span>{label}</span>
        </span>
    );
};

export default WarehouseTag;