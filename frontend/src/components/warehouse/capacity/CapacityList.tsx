import { useState } from "react";
import { LayoutGrid, List, Plus } from "lucide-react";
import { useCapacities } from "@/hooks/warehouse/useCapacity";
import CapacityCard from "./CapacityCard";
import CapacityTable from "./CapacityTable";
import CapacityFilters from "./CapacityFilters";
import CapacityCreateForm from "./CapacityCreateForm";
import CapacityLimitForm from "./CapacityLimitForm";
import CapacityDeleteDialog from "./CapacityDeleteDialog";
import WarehouseEmptyState from "../common/WarehouseEmptyState";
import type { Capacity } from "@/types/warehouse";
import type { CapacityListParams } from "@/services/warehouse/capacity.service";

interface CapacityListProps {
    slug: string;
    warehouseId: number | string;
}

export const CapacityList = ({ slug, warehouseId }: CapacityListProps) => {
    const { items, loading, fetch } = useCapacities(slug, warehouseId);
    const capacities = items as Capacity[];
    const [viewMode, setViewMode] = useState<"grid" | "table">("grid");
    const [filters, setFilters] = useState<CapacityListParams>({});

    const [isCreateOpen, setIsCreateOpen] = useState(false);
    const [editLimitItem, setEditLimitItem] = useState<Capacity | null>(null);
    const [deleteItem, setDeleteItem] = useState<Capacity | null>(null);

    const handleFilterChange = (newFilters: CapacityListParams) => {
        setFilters(newFilters);
        fetch(newFilters);
    };

    return (
        <div className="war-page-container">
            <div className="war-page-header">
                <div>
                    <h1 className="war-page-title">Capacity Management</h1>
                    <p className="war-text-secondary">Manage volumetric limits and weight constraints for the warehouse.</p>
                </div>
                <button className="war-btn-primary" onClick={() => setIsCreateOpen(true)}><Plus size={16} /> Add Limit</button>
            </div>

            <div className="war-toolbar">
                <CapacityFilters filters={filters} onChange={handleFilterChange} />
                <div className="war-view-toggle">
                    <button className={`war-icon-btn ${viewMode === "grid" ? "active" : ""}`} onClick={() => setViewMode("grid")}><LayoutGrid size={16} /></button>
                    <button className={`war-icon-btn ${viewMode === "table" ? "active" : ""}`} onClick={() => setViewMode("table")}><List size={16} /></button>
                </div>
            </div>

            {loading && capacities.length === 0 ? (
                <div className="war-text-center war-p-8">Loading capacities...</div>
            ) : capacities.length === 0 ? (
                <WarehouseEmptyState title="No capacity limits" description="Add a capacity limit to start tracking utilization for this warehouse." action={<button className="war-btn-primary" onClick={() => setIsCreateOpen(true)}>Create Limit</button>} />
            ) : viewMode === "grid" ? (
                <div className="war-grid">
                    {capacities.map((c: Capacity) => (
                        <CapacityCard key={c.id} capacity={c} onEditLimit={setEditLimitItem} onDelete={setDeleteItem} />
                    ))}
                </div>
            ) : (
                <CapacityTable data={capacities} onEditLimit={setEditLimitItem} onDelete={setDeleteItem} />
            )}

            {isCreateOpen && (
                <div className="war-dialog-overlay">
                    <div className="war-dialog"><CapacityCreateForm slug={slug} warehouseId={warehouseId} onClose={() => setIsCreateOpen(false)} onSuccess={() => { setIsCreateOpen(false); fetch(filters); }} /></div>
                </div>
            )}
            {editLimitItem && (
                <div className="war-dialog-overlay">
                    <div className="war-dialog"><CapacityLimitForm slug={slug} warehouseId={warehouseId} capacity={editLimitItem} onClose={() => setEditLimitItem(null)} onSuccess={() => { setEditLimitItem(null); fetch(filters); }} /></div>
                </div>
            )}

            <CapacityDeleteDialog isOpen={!!deleteItem} slug={slug} warehouseId={warehouseId} capacity={deleteItem} onClose={() => setDeleteItem(null)} onSuccess={() => { setDeleteItem(null); fetch(filters); }} />
        </div>
    );
};

export default CapacityList;