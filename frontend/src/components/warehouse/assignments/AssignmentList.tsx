import { useState } from "react";
import { LayoutGrid, List, UserPlus, Users } from "lucide-react";
import { useAssignments } from "@/hooks/warehouse/useAssignments";
import AssignmentCard from "./AssignmentCard";
import AssignmentTable from "./AssignmentTable";
import AssignmentFilters from "./AssignmentFilters";
import AssignmentUserForm from "./AssignmentUserForm";
import AssignmentBulkForm from "./AssignmentBulkForm";
import AssignmentRoleForm from "./AssignmentRoleForm";
import AssignmentStatusDialog from "./AssignmentStatusDialog";
import AssignmentRevokeDialog from "./AssignmentRevokeDialog";
import WarehouseEmptyState from "../common/WarehouseEmptyState";
import type { Assignment } from "@/types/warehouse";
import type { AssignmentListParams } from "@/services/warehouse/assignment.service";

interface AssignmentListProps {
    slug: string;
    warehouseId: number | string;
}

export const AssignmentList = ({ slug, warehouseId }: AssignmentListProps) => {
    const { items, loading, fetch } = useAssignments(slug, warehouseId);
    const assignments = items as Assignment[];
    const [viewMode, setViewMode] = useState<"grid" | "table">("table");
    const [filters, setFilters] = useState<AssignmentListParams>({});

    const [isCreateOpen, setIsCreateOpen] = useState(false);
    const [isBulkOpen, setIsBulkOpen] = useState(false);
    const [roleItem, setRoleItem] = useState<Assignment | null>(null);
    const [statusItem, setStatusItem] = useState<Assignment | null>(null);
    const [revokeItem, setRevokeItem] = useState<Assignment | null>(null);

    const handleFilterChange = (newFilters: AssignmentListParams) => {
        setFilters(newFilters);
        fetch(newFilters);
    };

    return (
        <div className="war-page-container">
            <div className="war-page-header">
                <div>
                    <h1 className="war-page-title">Staff Assignments</h1>
                    <p className="war-text-secondary">Manage who has access to this warehouse and their roles.</p>
                </div>
                <div className="war-flex-row">
                    <button className="war-btn-secondary" onClick={() => setIsBulkOpen(true)}><Users size={16} /> Bulk Assign</button>
                    <button className="war-btn-primary" onClick={() => setIsCreateOpen(true)}><UserPlus size={16} /> Assign User</button>
                </div>
            </div>

            <div className="war-toolbar">
                <AssignmentFilters filters={filters} onChange={handleFilterChange} />
                <div className="war-view-toggle">
                    <button className={`war-icon-btn ${viewMode === "table" ? "active" : ""}`} onClick={() => setViewMode("table")}><List size={16} /></button>
                    <button className={`war-icon-btn ${viewMode === "grid" ? "active" : ""}`} onClick={() => setViewMode("grid")}><LayoutGrid size={16} /></button>
                </div>
            </div>

            {loading && assignments.length === 0 ? (
                <div className="war-text-center war-p-8">Loading assignments...</div>
            ) : assignments.length === 0 ? (
                <WarehouseEmptyState title="No assignments found" description="Assign users to this warehouse to grant them operational access." action={<button className="war-btn-primary" onClick={() => setIsCreateOpen(true)}>Assign First User</button>} />
            ) : viewMode === "table" ? (
                <AssignmentTable data={assignments} onEditRole={setRoleItem} onStatus={setStatusItem} onRevoke={setRevokeItem} />
            ) : (
                <div className="war-grid">
                    {assignments.map((a: Assignment) => (
                        <AssignmentCard key={a.id} assignment={a} onEditRole={setRoleItem} onStatus={setStatusItem} onRevoke={setRevokeItem} />
                    ))}
                </div>
            )}

            {isCreateOpen && (
                <div className="war-dialog-overlay">
                    <div className="war-dialog"><AssignmentUserForm slug={slug} warehouseId={warehouseId} onClose={() => setIsCreateOpen(false)} onSuccess={() => { setIsCreateOpen(false); fetch(filters); }} /></div>
                </div>
            )}
            {isBulkOpen && (
                <div className="war-dialog-overlay">
                    <div className="war-dialog"><AssignmentBulkForm slug={slug} warehouseId={warehouseId} onClose={() => setIsBulkOpen(false)} onSuccess={() => { setIsBulkOpen(false); fetch(filters); }} /></div>
                </div>
            )}
            {roleItem && (
                <div className="war-dialog-overlay">
                    <div className="war-dialog"><AssignmentRoleForm slug={slug} warehouseId={warehouseId} assignment={roleItem} onClose={() => setRoleItem(null)} onSuccess={() => { setRoleItem(null); fetch(filters); }} /></div>
                </div>
            )}

            <AssignmentStatusDialog isOpen={!!statusItem} slug={slug} warehouseId={warehouseId} assignment={statusItem} onClose={() => setStatusItem(null)} onSuccess={() => { setStatusItem(null); fetch(filters); }} />
            <AssignmentRevokeDialog isOpen={!!revokeItem} slug={slug} warehouseId={warehouseId} assignment={revokeItem} onClose={() => setRevokeItem(null)} onSuccess={() => { setRevokeItem(null); fetch(filters); }} />
        </div>
    );
};

export default AssignmentList;