import { useState } from "react";
import { X, Users } from "lucide-react";
import { useAssignments } from "@/hooks/warehouse/useAssignments";
import type { AssignmentRole } from "@/types/warehouse";

interface AssignmentBulkFormProps {
    slug: string;
    warehouseId: number | string;
    onClose: () => void;
    onSuccess: () => void;
}

export const AssignmentBulkForm = ({ slug, warehouseId, onClose, onSuccess }: AssignmentBulkFormProps) => {
    const { bulkCreate, submitting } = useAssignments(slug, warehouseId, false);
    const [userIds, setUserIds] = useState("");
    const [role, setRole] = useState<AssignmentRole>("operator");

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        const users = userIds.split(",").map(id => id.trim()).filter(Boolean).map(Number);
        if (!users.length) return;
        try {
            await bulkCreate({ users, role });
            onSuccess();
        } catch (err) { }
    };

    return (
        <form className="war-form" onSubmit={handleSubmit}>
            <div className="war-form-header">
                <div className="war-flex-row gap-2">
                    <Users size={20} className="war-text-primary" />
                    <h2 className="war-form-title">Bulk Assign Users</h2>
                </div>
                <button type="button" className="war-icon-btn" onClick={onClose}><X size={16} /></button>
            </div>
            <div className="war-form-body">
                <div className="war-input-group">
                    <label className="war-label">User IDs (Comma separated) *</label>
                    <textarea className="war-input" rows={3} required value={userIds} onChange={(e) => setUserIds(e.target.value)} placeholder="1, 2, 3..." />
                </div>
                <div className="war-input-group">
                    <label className="war-label">Role *</label>
                    <select className="war-select full-width" value={role} onChange={(e) => setRole(e.target.value as AssignmentRole)}>
                        <option value="operator">Operator</option>
                        <option value="picker">Picker</option>
                        <option value="packer">Packer</option>
                        <option value="receiver">Receiver</option>
                    </select>
                </div>
            </div>
            <div className="war-form-footer">
                <button type="button" className="war-btn-secondary" onClick={onClose}>Cancel</button>
                <button type="submit" className="war-btn-primary" disabled={submitting || !userIds.trim()}>{submitting ? "Assigning..." : "Bulk Assign"}</button>
            </div>
        </form>
    );
};

export default AssignmentBulkForm;