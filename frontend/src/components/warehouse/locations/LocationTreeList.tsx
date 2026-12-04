import { useState } from "react";
import { Plus, Search, RefreshCw, List, GitBranch } from "lucide-react";
import { useLocationTree, useLocations } from "@/hooks/warehouse/useLocations";
import { buildLocationTree } from "@/utils/warehouse/hierarchy.util";
import LocationTree from "./LocationTree";
import LocationTreeTable from "./LocationTreeTable";
import WarehouseEmptyState from "../common/WarehouseEmptyState";
import LocationCreateForm from "./LocationCreateForm";
import LocationEditForm from "./LocationEditForm";
import LocationMoveDialog from "./LocationMoveDialog";
import LocationSetDefaultDialog from "./LocationSetDefaultDialog";
import LocationDeleteDialog from "./LocationDeleteDialog";
import type { Location } from "@/types/warehouse";

interface LocationTreeListProps {
    slug: string;
    warehouseId: number | string;
}

export const LocationTreeList = ({ slug, warehouseId }: LocationTreeListProps) => {
    // We fetch both the tree (for hierarchy) and the flat list (for the table)
    const { data: treeData, loading: treeLoading, fetch: fetchTree } = useLocationTree(slug, warehouseId);
    const { items: flatData, loading: flatLoading, fetch: fetchFlat } = useLocations(slug, warehouseId);

    const [viewMode, setViewMode] = useState<"tree" | "table">("tree");
    const [search, setSearch] = useState("");
    const [isCreateOpen, setIsCreateOpen] = useState(false);
    const [editItem, setEditItem] = useState<Location | null>(null);
    const [moveItem, setMoveItem] = useState<Location | null>(null);
    const [deleteItem, setDeleteItem] = useState<Location | null>(null);
    const [defaultItem, setDefaultItem] = useState<Location | null>(null);

    const handleRefresh = () => {
        fetchTree();
        fetchFlat();
    };

    // 1. Filter for Tree View
    const tree = buildLocationTree(treeData || []);
    const filteredTree = search
        ? tree.filter(n => n.name.toLowerCase().includes(search.toLowerCase()) || n.code.toLowerCase().includes(search.toLowerCase()))
        : tree;

    // 2. Filter for Table View
    const filteredFlatData = flatData.filter((loc: any) =>
        loc.name.toLowerCase().includes(search.toLowerCase()) ||
        loc.code.toLowerCase().includes(search.toLowerCase())
    );

    return (
        <div className="war-page-container">
            <div className="war-page-header">
                <div>
                    <h1 className="war-page-title">Location Hierarchy</h1>
                    <p className="war-text-secondary">Manage bins, racks, and zones for this warehouse.</p>
                </div>
                <button className="war-btn-primary" onClick={() => setIsCreateOpen(true)}><Plus size={16} /> Add Location</button>
            </div>

            <div className="war-toolbar">
                <div className="war-search-wrap">
                    <Search size={16} className="war-search-icon" />
                    <input className="war-input war-search-input" placeholder="Search locations..." value={search} onChange={(e) => setSearch(e.target.value)} />
                </div>
                <div className="war-flex-row">
                    <button className="war-btn-secondary" onClick={handleRefresh}><RefreshCw size={16} /> Refresh</button>
                    <div className="war-view-toggle">
                        <button className={`war-icon-btn ${viewMode === "tree" ? "active" : ""}`} onClick={() => setViewMode("tree")}><GitBranch size={16} /></button>
                        <button className={`war-icon-btn ${viewMode === "table" ? "active" : ""}`} onClick={() => setViewMode("table")}><List size={16} /></button>
                    </div>
                </div>
            </div>

            {(treeLoading || flatLoading) && !treeData ? (
                <div className="war-text-center war-p-8">Loading hierarchy...</div>
            ) : filteredTree.length === 0 && filteredFlatData.length === 0 ? (
                <WarehouseEmptyState title="No locations found" description="Create a zone or bin to start organizing your warehouse." action={<button className="war-btn-primary" onClick={() => setIsCreateOpen(true)}>Create Location</button>} />
            ) : viewMode === "tree" ? (
                <div className="war-tree-container">
                    <LocationTree nodes={filteredTree} warehouseId={warehouseId} onEdit={setEditItem} onDelete={setDeleteItem} onMove={setMoveItem} onSetDefault={setDefaultItem} />
                </div>
            ) : (
                <LocationTreeTable data={filteredFlatData as any} warehouseId={warehouseId} onEdit={setEditItem} onDelete={setDeleteItem} onMove={setMoveItem} onSetDefault={setDefaultItem} />
            )}

            {isCreateOpen && (
                <div className="war-dialog-overlay">
                    <div className="war-dialog"><LocationCreateForm slug={slug} warehouseId={warehouseId} onClose={() => setIsCreateOpen(false)} onSuccess={() => { setIsCreateOpen(false); handleRefresh(); }} /></div>
                </div>
            )}
            {editItem && (
                <div className="war-dialog-overlay">
                    <div className="war-dialog"><LocationEditForm slug={slug} warehouseId={warehouseId} location={editItem} onClose={() => setEditItem(null)} onSuccess={() => { setEditItem(null); handleRefresh(); }} /></div>
                </div>
            )}

            <LocationMoveDialog isOpen={!!moveItem} slug={slug} warehouseId={warehouseId} location={moveItem} onClose={() => setMoveItem(null)} onSuccess={() => { setMoveItem(null); handleRefresh(); }} />
            <LocationDeleteDialog isOpen={!!deleteItem} slug={slug} warehouseId={warehouseId} location={deleteItem} onClose={() => setDeleteItem(null)} onSuccess={() => { setDeleteItem(null); handleRefresh(); }} />
            <LocationSetDefaultDialog isOpen={!!defaultItem} slug={slug} warehouseId={warehouseId} location={defaultItem} onClose={() => setDefaultItem(null)} onSuccess={() => { setDefaultItem(null); handleRefresh(); }} />
        </div>
    );
};

export default LocationTreeList;