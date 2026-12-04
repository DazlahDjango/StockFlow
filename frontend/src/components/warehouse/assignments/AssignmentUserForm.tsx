import { useState } from "react";
import { X, UserPlus } from "lucide-react";
import { useAssignments } from "@/hooks/warehouse/useAssignments";
import type { AssignmentRole } from "@/types/warehouse";

interface AssignmentUserFormProps {
    slug: string;
    warehouseId: number | string;
    onClose: () => void;
    onSuccess: () => void;
}

export const AssignmentUserForm = ({ slug, warehouseId, onClose, onSuccess }: AssignmentUserFormProps) => {
    const { create, submitting } = useAssignments(slug, warehouseId, false);
    const [userId, setUserId] = useState("");
    const [role, setRole] = useState<AssignmentRole>("operator");
    const [notes, setNotes] = useState("");

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        try {
            await create({ user: Number(userId), role, notes });
            onSuccess();
        } catch (err) { }
    };

    return (
        <form className="war-form" onSubmit={handleSubmit}>
            <div className="war-form-header">
                <div className="war-flex-row gap-2">
                    <UserPlus size={20} className="war-text-primary" />
                    <h2 className="war-form-title">Assign User</h2>
                </div>
                <button type="button" className="war-icon-btn" onClick={onClose}><X size={16} /></button>
            </div>
            <div className="war-form-body">
                <div className="war-input-group">
                    <label className="war-label">User ID (UUID) *</label>
                    <input className="war-input" required value={userId} onChange={(e) => setUserId(e.target.value)} placeholder="Enter user ID" />
                </div>
                <div className="war-input-group">
                    <label className="war-label">Role *</label>
                    <select className="war-select full-width" value={role} onChange={(e) => setRole(e.target.value as AssignmentRole)}>
                        <option value="manager">Manager</option>
                        <option value="supervisor">Supervisor</option>
                        <option value="operator">Operator</option>
                        <option value="receiver">Receiver</option>
                        <option value="picker">Picker</option>
                        <option value="dispatcher">Dispatcher</option>
                        <option value="auditor">Auditor</option>
                    </select>
                </div>
                <div className="war-input-group">
                    <label className="war-label">Notes (Optional)</label>
                    <textarea className="war-input" rows={3} value={notes} onChange={(e) => setNotes(e.target.value)} placeholder="Additional instructions..." />
                </div>
            </div>
            <div className="war-form-footer">
                <button type="button" className="war-btn-secondary" onClick={onClose}>Cancel</button>
                <button type="submit" className="war-btn-primary" disabled={submitting || !userId}>{submitting ? "Assigning..." : "Assign User"}</button>
            </div>
        </form>
    );
};

export default AssignmentUserForm;