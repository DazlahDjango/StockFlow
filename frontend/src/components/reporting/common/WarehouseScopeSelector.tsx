// frontend/src/components/reporting/common/WarehouseScopeSelector.tsx

import { useState } from "react";
import { LuWarehouse, LuCheck, LuX } from "react-icons/lu";
import { useWarehouseScope } from "@/hooks/reporting/useWarehouseScope";
import type { Warehouse } from "@/types/warehouse";

export interface WarehouseScopeSelectorProps {
    warehouses?: Warehouse[];
    label?: string;
    className?: string;
    compact?: boolean;
}

const WarehouseScopeSelector = ({ warehouses = [], label = "Warehouses", className = "", compact = false }: WarehouseScopeSelectorProps) => {
    const { warehouseIds, isAllLocations, addWarehouse, removeWarehouse, clearWarehouses } = useWarehouseScope();
    const [open, setOpen] = useState(false);

    const toggle = (id: number) => {
        if (warehouseIds.includes(id)) removeWarehouse(id);
        else addWarehouse(id);
    };

    return (
        <div className={`rpt-scope-selector ${compact ? "rpt-scope-selector--compact" : ""} ${className}`.trim()}>
            <button type="button" className="rpt-scope-selector__trigger" onClick={() => setOpen((prev) => !prev)} aria-expanded={open}>
                <LuWarehouse size={14} />
                <span className="rpt-scope-selector__label">
                    {isAllLocations ? "All locations" : `${warehouseIds.length} selected`}
                </span>
            </button>
            {open && (
                <div className="rpt-scope-selector__menu" role="listbox" aria-label={label}>
                    <button
                        type="button"
                        className={`rpt-scope-selector__option ${isAllLocations ? "rpt-scope-selector__option--active" : ""}`}
                        onClick={() => { clearWarehouses(); setOpen(false); }}
                    >
                        <span>All locations</span>
                        {isAllLocations && <LuCheck size={14} />}
                    </button>
                    {warehouses.map((wh) => {
                        const selected = warehouseIds.includes(Number(wh.id));
                        return (
                            <button
                                key={wh.id}
                                type="button"
                                className={`rpt-scope-selector__option ${selected ? "rpt-scope-selector__option--active" : ""}`}
                                onClick={() => toggle(Number(wh.id))}
                            >
                                <span>{wh.name}</span>
                                {selected && <LuCheck size={14} />}
                            </button>
                        );
                    })}
                    <button type="button" className="rpt-scope-selector__close" onClick={() => setOpen(false)} aria-label="Close">
                        <LuX size={14} />
                    </button>
                </div>
            )}
            {!isAllLocations && (
                <button type="button" className="rpt-scope-selector__clear" onClick={clearWarehouses}>
                    Clear
                </button>
            )}
        </div>
    );
};

export default WarehouseScopeSelector;