import { useState } from "react";
import { X, Shield } from "lucide-react";
import { useAssignments } from "@/hooks/warehouse/useAssignments";
import type { Assignment, AssignmentRole } from "@/types/warehouse";

interface AssignmentRoleFormProps {
    slug: string;
    warehouseId: number | string;
    assignment: Assignment;
    onClose: () => void;
    onSuccess: () => void;
}

export const AssignmentRoleForm = ({ slug, warehouseId, assignment, onClose, onSuccess }: AssignmentRoleFormProps) => {
    const { updateRole, submitting } = useAssignments(slug, warehouseId, false);
    const [role, setRole] = useState<AssignmentRole>(assignment.role);

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        try {
            await updateRole(assignment.id, { role });
            onSuccess();
        } catch (err) { }
    };

    return (
        <form className="war-form" onSubmit={handleSubmit}>
            <div className="war-form-header">
                <div className="war-flex-row gap-2">
                    <Shield size={20} className="war-text-primary" />
                    <h2 className="war-form-title">Update Role</h2>
                </div>
                <button type="button" className="war-icon-btn" onClick={onClose}><X size={16} /></button>
            </div>
            <div className="war-form-body">
                <p className="war-text-secondary">Update role for <strong>{assignment.user_name || assignment.user_email}</strong>.</p>
                <div className="war-input-group">
                    <label className="war-label">Role *</label>
                    <select className="war-select full-width" value={role} onChange={(e) => setRole(e.target.value as AssignmentRole)}>
                        <option value="manager">Manager</option>
                        <option value="supervisor">Supervisor</option>
                        <option value="operator">Operator</option>
                        <option value="viewer">Viewer</option>
                    </select>
                </div>
            </div>
            <div className="war-form-footer">
                <button type="button" className="war-btn-secondary" onClick={onClose}>Cancel</button>
                <button type="submit" className="war-btn-primary" disabled={submitting || role === assignment.role}>{submitting ? "Saving..." : "Update Role"}</button>
            </div>
        </form>
    );
};

export default AssignmentRoleForm;