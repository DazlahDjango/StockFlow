import { useState } from "react";
import { X, Play, Pause } from "lucide-react";
import { useAssignments } from "@/hooks/warehouse/useAssignments";
import type { Assignment } from "@/types/warehouse";

interface AssignmentStatusDialogProps {
    isOpen: boolean;
    slug: string;
    warehouseId: number | string;
    assignment: Assignment | null;
    onClose: () => void;
    onSuccess: () => void;
}

export const AssignmentStatusDialog = ({ isOpen, slug, warehouseId, assignment, onClose, onSuccess }: AssignmentStatusDialogProps) => {
    const { suspend, resume, submitting } = useAssignments(slug, warehouseId, false);
    const [reason, setReason] = useState("");

    if (!isOpen || !assignment) return null;

    const handleAction = async (isSuspend: boolean) => {
        try {
            if (isSuspend) await suspend(assignment.id, reason);
            else await resume(assignment.id);
            onSuccess();
        } catch (err) { }
    };

    const isSuspended = assignment.status === "suspended";

    return (
        <div className="war-dialog-overlay">
            <div className="war-dialog">
                <div className="war-dialog-header">
                    <h3 className="war-dialog-title">{isSuspended ? "Resume Assignment" : "Suspend Assignment"}</h3>
                    <button className="war-icon-btn" onClick={onClose}><X size={16} /></button>
                </div>
                <div className="war-dialog-body">
                    <p className="war-text-secondary mb-4">
                        {isSuspended
                            ? `Resume access for ${assignment.user_name || assignment.user_email}?`
                            : `Suspend access for ${assignment.user_name || assignment.user_email}? They will not be able to log operations.`}
                    </p>
                    {!isSuspended && (
                        <div className="war-input-group">
                            <label className="war-label">Reason</label>
                            <input className="war-input" value={reason} onChange={(e) => setReason(e.target.value)} placeholder="e.g. On leave" />
                        </div>
                    )}
                </div>
                <div className="war-dialog-footer">
                    <button className="war-btn-secondary" onClick={onClose} disabled={submitting}>Cancel</button>
                    <button className={isSuspended ? "war-btn-primary" : "war-btn-danger"} onClick={() => handleAction(!isSuspended)} disabled={submitting}>
                        {submitting ? "Processing..." : isSuspended ? <><Play size={16} /> Resume</> : <><Pause size={16} /> Suspend</>}
                    </button>
                </div>
            </div>
        </div>
    );
};

export default AssignmentStatusDialog;