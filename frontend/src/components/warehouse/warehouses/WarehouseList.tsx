import { useState } from "react";
import { LayoutGrid, List, Plus } from "lucide-react";
import { useWarehouses } from "@/hooks/warehouse/useWarehouses";
import WarehouseCard from "./WarehouseCard";
import WarehouseTable from "./WarehouseTable";
import WarehouseFilters from "./WarehouseFilters";
import WarehouseEmptyState from "../common/WarehouseEmptyState";
import WarehouseCreateForm from "./WarehouseCreateForm";
import WarehouseEditForm from "./WarehouseEditForm";
import WarehouseDeleteDialog from "./WarehouseDeleteDialog";
import WarehouseLifecycleDialog from "./WarehouseLifecycleDialog";
import type { Warehouse } from "@/types/warehouse";
import type { WarehouseListParams } from "@/services/warehouse/warehouse.service";

interface WarehouseListProps {
    slug: string;
}

export const WarehouseList = ({ slug }: WarehouseListProps) => {
    const { items, loading, fetch } = useWarehouses(slug);
    const [viewMode, setViewMode] = useState<"grid" | "table">("grid");
    const [filters, setFilters] = useState<WarehouseListParams>({});

    const [isCreateOpen, setIsCreateOpen] = useState(false);
    const [editItem, setEditItem] = useState<Warehouse | null>(null);
    const [deleteItem, setDeleteItem] = useState<Warehouse | null>(null);
    const [lifecycleItem, setLifecycleItem] = useState<Warehouse | null>(null);

    const handleFilterChange = (newFilters: WarehouseListParams) => {
        setFilters(newFilters);
        fetch(newFilters);
    };

    return (
        <div className="war-page-container">
            <div className="war-page-header">
                <div>
                    <h1 className="war-page-title">Warehouses</h1>
                    <p className="war-text-secondary">Manage your storage locations and their operations.</p>
                </div>
                <button className="war-btn-primary" onClick={() => setIsCreateOpen(true)}><Plus size={16} /> Add Warehouse</button>
            </div>

            <div className="war-toolbar">
                <WarehouseFilters filters={filters} onChange={handleFilterChange} />
                <div className="war-view-toggle">
                    <button className={`war-icon-btn ${viewMode === "grid" ? "active" : ""}`} onClick={() => setViewMode("grid")}><LayoutGrid size={16} /></button>
                    <button className={`war-icon-btn ${viewMode === "table" ? "active" : ""}`} onClick={() => setViewMode("table")}><List size={16} /></button>
                </div>
            </div>

            {loading && items.length === 0 ? (
                <div className="war-text-center war-p-8">Loading warehouses...</div>
            ) : items.length === 0 ? (
                <WarehouseEmptyState title="No warehouses found" description="Get started by creating your first warehouse to track inventory." action={<button className="war-btn-primary" onClick={() => setIsCreateOpen(true)}>Create Warehouse</button>} />
            ) : viewMode === "grid" ? (
                <div className="war-grid">
                    {items.map((w: any) => (
                        <WarehouseCard key={w.id} warehouse={w} onEdit={setEditItem} onDelete={setDeleteItem} onLifecycle={setLifecycleItem} onSetDefault={() => { }} />
                    ))}
                </div>
            ) : (
                <WarehouseTable data={items as any} onEdit={setEditItem} onDelete={setDeleteItem} onLifecycle={setLifecycleItem} onSetDefault={() => { }} />
            )}

            {isCreateOpen && (
                <div className="war-dialog-overlay">
                    <div className="war-dialog"><WarehouseCreateForm slug={slug} onClose={() => setIsCreateOpen(false)} onSuccess={() => { setIsCreateOpen(false); fetch(filters); }} /></div>
                </div>
            )}

            {editItem && (
                <div className="war-dialog-overlay">
                    <div className="war-dialog"><WarehouseEditForm slug={slug} warehouse={editItem} onClose={() => setEditItem(null)} onSuccess={() => { setEditItem(null); fetch(filters); }} /></div>
                </div>
            )}

            <WarehouseDeleteDialog isOpen={!!deleteItem} slug={slug} warehouse={deleteItem} onClose={() => setDeleteItem(null)} onSuccess={() => { setDeleteItem(null); fetch(filters); }} />
            <WarehouseLifecycleDialog isOpen={!!lifecycleItem} slug={slug} warehouse={lifecycleItem} onClose={() => setLifecycleItem(null)} onSuccess={() => { setLifecycleItem(null); fetch(filters); }} />
        </div>
    );
};

export default WarehouseList;